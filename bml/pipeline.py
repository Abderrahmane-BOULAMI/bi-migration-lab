"""Run the stack end to end: ingestion (two loads), dbt build, legacy reports."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import duckdb
import pandas as pd

from .config import DBT_DIR, INITIAL_AS_OF, LEGACY_DIR, WAREHOUSE
from .ingest import ingest


def fresh_warehouse(path: Path = WAREHOUSE) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    for p in (path, path.with_suffix(".duckdb.wal")):
        if p.exists():
            p.unlink()
    return path


def load(src_dir: Path, path: Path = WAREHOUSE) -> pd.DataFrame:
    """Initial load as the source stood at the end of 2024, then the delta, then an idempotence rerun."""
    con = duckdb.connect(str(path))
    try:
        audit = []
        for label, as_of in (("initial", INITIAL_AS_OF), ("delta", None), ("rerun", None)):
            audit += ingest(con, src_dir, as_of=as_of, run_label=label)
        return pd.DataFrame(audit)
    finally:
        con.close()


def dbt(args: list[str], path: Path = WAREHOUSE) -> dict:
    """Run dbt in a subprocess (it keeps the DuckDB file open otherwise); returns the parsed run_results.json."""
    exe = shutil.which("dbt") or str(Path(sys.executable).with_name("dbt"))
    env = {**os.environ, "BML_WAREHOUSE": str(path.resolve())}
    cmd = [exe, *args, "--project-dir", str(DBT_DIR), "--profiles-dir", str(DBT_DIR), "--quiet"]
    res = subprocess.run(cmd, env=env, capture_output=True, text=True)
    run_results = DBT_DIR / "target" / "run_results.json"
    out = json.loads(run_results.read_text()) if run_results.exists() else {}
    out["success"] = res.returncode == 0
    out["log"] = (res.stdout + res.stderr)[-4000:]
    return out


def summarise_dbt(run_results: dict) -> dict:
    counts: dict[str, dict[str, int]] = {}
    for r in run_results.get("results", []):
        kind = r["unique_id"].split(".")[0]
        counts.setdefault(kind, {}).setdefault(r["status"], 0)
        counts[kind][r["status"]] += 1
    return counts


def run_legacy_reports(path: Path = WAREHOUSE) -> dict[str, pd.DataFrame]:
    con = duckdb.connect(str(path), read_only=True)
    try:
        return {f.stem.split("_")[0]: con.execute(f.read_text()).df()
                for f in sorted((LEGACY_DIR / "reports").glob("R*.sql"))}
    finally:
        con.close()


def query(sql: str, path: Path = WAREHOUSE) -> pd.DataFrame:
    con = duckdb.connect(str(path), read_only=True)
    try:
        return con.execute(sql).df()
    finally:
        con.close()
