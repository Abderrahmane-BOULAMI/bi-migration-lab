"""Parity gate: every legacy KPI against its new model, month by month.

Status per KPI:
  match       every month within tolerance;
  explained   months differ, a decision covers it, and its reproduce_legacy query gives back the legacy number
              for every month (the explanation is proven, not asserted);
  unexplained anything else. The gate fails if one KPI is unexplained.
"""
from __future__ import annotations

from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import yaml

from .config import KPIS, WAREHOUSE


def load_kpis(path: Path = KPIS) -> dict:
    return yaml.safe_load(path.read_text())


def _new_values(con, kpi: dict) -> pd.DataFrame:
    keys = kpi["new"].get("keys", [])
    cols = ", ".join(["strftime(month_start, '%Y-%m') as month"] + [f"{k} as key_{i}" for i, k in enumerate(keys)])
    return con.execute(f"select {cols}, {kpi['new']['column']} as value from marts.{kpi['new']['model']}").df()


def _legacy_values(reports: dict[str, pd.DataFrame], kpi: dict) -> pd.DataFrame:
    df = reports[kpi["legacy"]["report"]]
    keys = kpi["legacy"].get("keys", [])
    out = df[["month"] + keys + [kpi["legacy"]["column"]]].copy()
    out.columns = ["month"] + [f"key_{i}" for i in range(len(keys))] + ["value"]
    return out


def _compare(legacy: pd.DataFrame, new: pd.DataFrame, tol: float) -> pd.DataFrame:
    keys = [c for c in legacy.columns if c != "value"]
    m = legacy.merge(new, on=keys, how="outer", suffixes=("_legacy", "_new"))
    for c in ("value_legacy", "value_new"):
        m[c] = pd.to_numeric(m[c], errors="coerce").astype(float)
    m["abs_diff"] = (m["value_new"] - m["value_legacy"]).abs()
    m["rel_diff"] = m["abs_diff"] / m["value_legacy"].abs().replace(0, np.nan)
    m["match"] = (m["abs_diff"] <= tol + 1e-9) & m["value_legacy"].notna() & m["value_new"].notna()
    return m


def run(reports: dict[str, pd.DataFrame], path: Path = WAREHOUSE, kpis: dict | None = None):
    """Returns (summary per KPI, detail per KPI and month)."""
    kpis = kpis or load_kpis()
    default_tol = kpis["defaults"]["abs_tolerance"]
    con = duckdb.connect(str(path), read_only=True)
    rows, details = [], []
    try:
        for kpi in kpis["kpis"]:
            tol = kpi.get("abs_tolerance", default_tol)
            cmp = _compare(_legacy_values(reports, kpi), _new_values(con, kpi), tol)
            cmp.insert(0, "kpi", kpi["id"])
            status, proof = "match", None
            if not cmp["match"].all():
                status = "unexplained"
                dec = kpi.get("decision")
                if dec and dec.get("reproduce_legacy"):
                    rep = con.execute(dec["reproduce_legacy"]).df()
                    chk = _compare(_legacy_values(reports, kpi)[["month", "value"]] if "key_0" not in cmp else
                                   _legacy_values(reports, kpi), rep, max(tol, 0.01 if tol >= 0.01 else 1e-6))
                    proof = bool(chk["match"].all())
                    status = "explained" if proof else "unexplained"
            details.append(cmp)
            tot_l, tot_n = cmp["value_legacy"].sum(), cmp["value_new"].sum()
            rows.append({
                "kpi": kpi["id"], "name": kpi["name"], "legacy_report": kpi["legacy"]["report"],
                "new_model": kpi["new"]["model"], "points": len(cmp), "points_matching": int(cmp["match"].sum()),
                "max_abs_diff": float(cmp["abs_diff"].max()), "max_rel_diff": float(cmp["rel_diff"].max(skipna=True) or 0),
                "legacy_total": float(tot_l), "new_total": float(tot_n),
                "status": status, "decision": (kpi.get("decision") or {}).get("id"), "explanation_proven": proof,
            })
    finally:
        con.close()
    return pd.DataFrame(rows), pd.concat(details, ignore_index=True)
