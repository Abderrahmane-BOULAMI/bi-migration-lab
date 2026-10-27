"""BigQuery readiness of the dbt project, checked without a BigQuery account.

For every compiled model:
  1. parse the DuckDB SQL, qualify it and annotate column types from the warehouse catalogue;
  2. apply the typed rewrites a plain dialect translation gets wrong:
       DATE_TRUNC on a DATE column      -> BigQuery DATE_TRUNC(col, MONTH), not TIMESTAMP_TRUNC
       GENERATE_SERIES over DATE values -> GENERATE_DATE_ARRAY, not GENERATE_ARRAY
  3. generate BigQuery Standard SQL and parse it again as BigQuery (syntax check), save it to bigquery/compiled/;
  4. translate the BigQuery SQL back to DuckDB, run it, and compare its rows with the model's real output
     (catches translations that parse but change the result).

What this does not prove: behaviour that only BigQuery shows (type coercions, quotas, cost). The project still
needs one run on a BigQuery dataset (`DBT_TARGET=prod dbt build`) before cut-over.
"""
from __future__ import annotations

import json
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import sqlglot
from sqlglot import exp
from sqlglot.optimizer import annotate_types, qualify

from .config import DBT_DIR, ROOT, WAREHOUSE

OUT_DIR = ROOT / "bigquery" / "compiled"


def _catalogue(con) -> dict:
    schema: dict = {}
    db = con.execute("select current_database()").fetchone()[0]
    for s, t, c, ty in con.execute(
            "select table_schema, table_name, column_name, data_type from information_schema.columns").fetchall():
        schema.setdefault(db, {}).setdefault(s, {}).setdefault(t, {})[c] = ty
    return schema


def _is_date(node) -> bool:
    return node is not None and node.type is not None and node.type.is_type(exp.DataType.Type.DATE)


def to_bigquery(sql: str, schema: dict) -> tuple[str, list[str]]:
    tree = sqlglot.parse_one(sql, read="duckdb")
    try:
        tree = qualify.qualify(tree, schema=schema, dialect="duckdb", validate_qualify_columns=False)
    except sqlglot.errors.SqlglotError:
        pass
    tree = annotate_types.annotate_types(tree, schema=schema, dialect="duckdb")
    fixes = []
    for node in list(tree.find_all(exp.TimestampTrunc)):
        if _is_date(node.this):
            node.replace(exp.DateTrunc(this=node.this.copy(), unit=node.args.get("unit")))
            fixes.append("DATE_TRUNC on DATE")
    for node in list(tree.find_all(exp.GenerateSeries)):
        if _is_date(node.args.get("start")):
            step = node.args.get("step")
            node.replace(exp.GenerateDateArray(start=node.args["start"].copy(), end=node.args["end"].copy(),
                                               step=step.copy() if step else None))
            fixes.append("GENERATE_DATE_ARRAY")
    bq = tree.sql("bigquery", pretty=True)
    sqlglot.parse_one(bq, read="bigquery")
    return bq, fixes


def back_to_duckdb(bq: str) -> str:
    """BigQuery SQL -> DuckDB, keeping BigQuery's NUMERIC precision (38, 9): an unparameterised DECIMAL means
    DECIMAL(18, 3) in DuckDB and would round every amount to three decimals."""
    tree = sqlglot.parse_one(bq, read="bigquery")
    for dt in tree.find_all(exp.DataType):
        if dt.is_type(exp.DataType.Type.DECIMAL) and not dt.expressions:
            dt.replace(exp.DataType.build("DECIMAL(38, 9)", dialect="duckdb"))
    return tree.sql("duckdb")


def _canon(df: pd.DataFrame) -> list[tuple]:
    """Rows as a sorted multiset of normalised values (numbers rounded to 6 decimals)."""
    def norm(v):
        if v is None or (isinstance(v, float) and np.isnan(v)) or v is pd.NaT:
            return "∅"
        if isinstance(v, (bool, np.bool_)):
            return str(bool(v))
        if isinstance(v, (int, float, np.integer, np.floating)) or type(v).__name__ == "Decimal":
            return f"{float(v):.6f}"
        return str(v)
    cols = sorted(df.columns, key=str.lower)
    return sorted(tuple(norm(v) for v in row) for row in df[cols].itertuples(index=False))


def _same_rows(a: pd.DataFrame, b: pd.DataFrame) -> bool:
    a = a.rename(columns=str.lower)
    b = b.rename(columns=str.lower)
    return a.shape == b.shape and set(a.columns) == set(b.columns) and _canon(a) == _canon(b)


def check(path: Path = WAREHOUSE, manifest_path: Path = DBT_DIR / "target" / "manifest.json") -> pd.DataFrame:
    manifest = json.loads(manifest_path.read_text())
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(path), read_only=True)
    schema = _catalogue(con)
    rows = []
    try:
        for node in sorted((n for n in manifest["nodes"].values() if n["resource_type"] == "model"),
                           key=lambda n: n["name"]):
            raw = node.get("raw_code", "")
            rec = {"model": node["name"], "layer": node["fqn"][1], "status": "ok", "fixes": "",
                   "bq_partitioned": "bq_month_partition" in raw, "bq_clustered": "bq_cluster" in raw, "error": ""}
            compiled = DBT_DIR / "target" / "compiled" / "bi_migration" / node["original_file_path"]
            try:
                bq, fixes = to_bigquery(compiled.read_text(), schema)
                rec["fixes"] = ", ".join(sorted(set(fixes)))
                (OUT_DIR / f"{node['name']}.sql").write_text(bq + "\n")
            except sqlglot.errors.SqlglotError as e:
                rows.append({**rec, "status": "bigquery_syntax_error", "error": str(e)[:200]})
                continue
            try:
                back = back_to_duckdb(bq)
                same = _same_rows(con.execute(f'select * from {node["schema"]}.{node["name"]}').df(),
                                  con.execute(back).df())
                rec["status"] = "ok" if same else "round_trip_mismatch"
            except duckdb.Error as e:
                rec["status"], rec["error"] = "round_trip_error", str(e)[:200]
            rows.append(rec)
    finally:
        con.close()
    return pd.DataFrame(rows)
