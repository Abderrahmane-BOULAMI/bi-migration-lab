"""Ingestion: ERP extract files -> raw schema of the warehouse.

One job per table, driven by contracts/erp_sources.yml:
  read (all text) -> visible rows at the source date -> rows changed since the last watermark
  -> typed cast -> reject rows that break the contract -> upsert on the primary key -> audit.
Each step has a Talend equivalent, listed in docs/talend_mapping.md.
"""
from __future__ import annotations

import time
import uuid
from datetime import datetime
from pathlib import Path

import duckdb
import yaml

from .config import CONTRACT, snake
from .data import sha256

AUDIT_DDL = """
create schema if not exists raw;
create table if not exists raw._load_audit (
  run_id varchar, run_label varchar, table_name varchar, mode varchar, file_sha256 varchar,
  rows_read bigint, rows_in_scope bigint, rows_new bigint, rows_updated bigint, rows_rejected bigint,
  watermark_from timestamp, watermark_to timestamp, started_at timestamp, duration_s double);
create table if not exists raw._watermarks (table_name varchar primary key, watermark timestamp);
create table if not exists raw._rejects (
  run_id varchar, table_name varchar, reason varchar, row_key varchar, rejected_at timestamp);
"""


def load_contract(path: Path = CONTRACT) -> dict:
    return yaml.safe_load(path.read_text())


def _kept(meta: dict) -> list[dict]:
    return [c for c in meta["columns"] if c["keep"]]


def _ensure_table(con, table: str, meta: dict) -> str:
    target = f"raw.{snake(table)}"
    cols = ", ".join(f'"{c["name"]}" {c["type"]}' for c in _kept(meta))
    pk = ", ".join(f'"{k}"' for k in meta["primary_key"])
    con.execute(f"create table if not exists {target} ({cols}, _loaded_at timestamp, _run_id varchar, primary key ({pk}))")
    return target


def _read_text(con, path: Path, meta: dict, delim: str):
    spec = "{" + ", ".join(f"'{c['name']}': 'VARCHAR'" for c in meta["columns"]) + "}"
    return con.sql(
        f"select * from read_csv('{path.as_posix()}', delim='{delim}', header=false, columns={spec}, "
        f"quote='', escape='', auto_detect=false, all_varchar=true)")


def ingest_table(con, table: str, meta: dict, src_dir: Path, run_id: str, run_label: str,
                 as_of: str | None, delim: str = "\t") -> dict:
    t0 = time.time()
    started = datetime.now()
    target = _ensure_table(con, table, meta)
    path = src_dir / meta["file"]
    text = _read_text(con, path, meta, delim)
    con.register("_src", text)
    rows_read = con.execute("select count(*) from _src").fetchone()[0]

    wm_col = meta["watermark"]
    # Master data is reloaded in full: its change date is not a reliable marker (see docs/as_is_study.md).
    # Transactions are loaded incrementally; as_of simulates the state of the source at an earlier date.
    scope, wm_from = "true", None
    if meta["mode"] == "incremental":
        if as_of is not None:
            scope = f"try_cast(\"{wm_col}\" as timestamp) <= timestamp '{as_of}'"
        row = con.execute("select watermark from raw._watermarks where table_name = ?", [table]).fetchone()
        wm_from = row[0] if row else None
        if wm_from is not None:
            # inclusive: rows stamped exactly at the watermark are re-read; the upsert keeps this idempotent
            scope += f" and try_cast(\"{wm_col}\" as timestamp) >= timestamp '{wm_from}'"
    con.execute(f"create or replace temp table _scope as select * from _src where {scope}")
    in_scope = con.execute("select count(*) from _scope").fetchone()[0]

    kept = _kept(meta)
    casts = ", ".join(f"try_cast(nullif(\"{c['name']}\", '') as {c['type']}) as \"{c['name']}\"" for c in kept)
    checks = []
    for c in kept:
        n = c["name"]
        checks.append(f"when nullif(\"{n}\", '') is not null and try_cast(\"{n}\" as {c['type']}) is null "
                      f"then 'type: {n} is not {c['type']}'")
        if not c["nullable"]:
            checks.append(f"when nullif(\"{n}\", '') is null then 'not null: {n} is empty'")
    pk = meta["primary_key"]
    key_expr = " || '|' || ".join(f"coalesce(\"{k}\", '')" for k in pk)
    con.execute(f"""
        create or replace temp table _typed as
        select {casts},
               case {' '.join(checks)} else null end as _reason,
               {key_expr} as _key,
               count(*) over (partition by {', '.join(f'"{k}"' for k in pk)}) as _dup
        from _scope""")
    con.execute("update _typed set _reason = 'duplicate primary key in batch' where _reason is null and _dup > 1")
    rejected = con.execute("select count(*) from _typed where _reason is not null").fetchone()[0]
    if rejected:
        con.execute("insert into raw._rejects select ?, ?, _reason, _key, current_timestamp from _typed "
                    "where _reason is not null", [run_id, table])

    pk_join = " and ".join(f't."{k}" = s."{k}"' for k in pk)
    existing = con.execute(f"select count(*) from _typed s where _reason is null and exists "
                           f"(select 1 from {target} t where {pk_join})").fetchone()[0]
    valid = con.execute("select count(*) from _typed where _reason is null").fetchone()[0]
    names = ", ".join(f'"{c["name"]}"' for c in kept)
    if meta["mode"] == "full":
        con.execute(f"delete from {target}")
    con.execute(f"insert or replace into {target} select {names}, current_timestamp, ? from _typed "
                f"where _reason is null", [run_id])
    wm_to = con.execute(f'select max("{wm_col}") from _typed where _reason is null').fetchone()[0]
    if wm_to is not None:
        con.execute("insert or replace into raw._watermarks values (?, ?)", [table, wm_to])

    rec = {
        "run_id": run_id, "run_label": run_label, "table_name": table, "mode": meta["mode"],
        "file_sha256": sha256(path), "rows_read": rows_read, "rows_in_scope": in_scope,
        "rows_new": valid - existing if meta["mode"] == "incremental" else valid,
        "rows_updated": existing if meta["mode"] == "incremental" else 0,
        "rows_rejected": rejected, "watermark_from": wm_from, "watermark_to": wm_to,
        "started_at": started, "duration_s": round(time.time() - t0, 3),
    }
    con.execute("insert into raw._load_audit values (" + ", ".join("?" * len(rec)) + ")", list(rec.values()))
    con.unregister("_src")
    return rec


def ingest(con: duckdb.DuckDBPyConnection, src_dir: Path, as_of: str | None = None,
           run_label: str = "", contract: dict | None = None) -> list[dict]:
    """Run every table job once. Returns one audit record per table."""
    contract = contract or load_contract()
    con.execute(AUDIT_DDL)
    run_id = uuid.uuid4().hex[:12]
    delim = contract["delimiter"].encode().decode("unicode_escape")
    return [ingest_table(con, t, meta, src_dir, run_id, run_label, as_of, delim)
            for t, meta in contract["tables"].items()]
