"""A small LookML query compiler: explore + fields -> SQL, run on the local warehouse.

It covers what this project's LookML uses (dimensions, dimension groups, sum / count / count_distinct / average /
number measures, left joins from the explore) so that:
  * the dashboard preview in app/dashboard.py is computed from the LookML definitions, not re-coded;
  * tests can check that a LookML measure gives the same numbers as the parity-approved dbt marts.
It is not Looker: no symmetric aggregates, no fanout protection beyond what the explores here need.
"""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

import duckdb
import lkml
import pandas as pd

from .config import LOOKER_DIR, WAREHOUSE

TIMEFRAME_SQL = {
    "date": "CAST({x} AS DATE)",
    "week": "CAST(DATE_TRUNC('week', {x}) AS DATE)",
    "month": "STRFTIME({x}, '%Y-%m')",
    "quarter": "STRFTIME({x}, '%Y') || '-Q' || CAST(EXTRACT(QUARTER FROM {x}) AS VARCHAR)",
    "year": "EXTRACT(YEAR FROM {x})",
}


@lru_cache(maxsize=4)
def _project(looker_dir: str) -> tuple[dict, dict]:
    d = Path(looker_dir)
    views = {}
    for f in d.glob("views/*.view.lkml"):
        for v in lkml.load(f.read_text()).get("views", []):
            views[v["name"]] = v
    model = lkml.load((d / "bi_migration.model.lkml").read_text())
    return views, {e["name"]: e for e in model.get("explores", [])}


class Compiler:
    def __init__(self, looker_dir: Path = LOOKER_DIR):
        self.views, self.explores = _project(str(looker_dir))

    def _view_fields(self, view: str) -> dict[str, tuple[str, dict]]:
        v = self.views[view]
        out = {d["name"]: ("dimension", d) for d in v.get("dimensions", [])}
        out |= {m["name"]: ("measure", m) for m in v.get("measures", [])}
        for g in v.get("dimension_groups", []):
            for tf in g.get("timeframes", []):
                out[f"{g['name']}_{tf}"] = ("dimension", {"name": f"{g['name']}_{tf}", "_group": g, "_tf": tf})
        return out

    def _dim_sql(self, view: str, field: dict) -> str:
        if "_group" in field:
            base = self._expand(view, field["_group"]["sql"])
            return TIMEFRAME_SQL[field["_tf"]].format(x=base)
        return self._expand(view, field["sql"])

    def _expand(self, view: str, sql: str) -> str:
        sql = sql.strip().rstrip(";").strip()
        sql = sql.replace("${TABLE}", view)
        fields = self._view_fields(view)

        def sub(m):
            kind, f = fields[m.group(1)]
            return f"({self._measure_sql(view, f) if kind == 'measure' else self._dim_sql(view, f)})"
        return re.sub(r"\$\{(\w+)\}", sub, sql)

    def _measure_sql(self, view: str, m: dict) -> str:
        t = m.get("type", "count")
        inner = self._expand(view, m["sql"]) if "sql" in m else None
        if t == "count":
            pk = next((d for d in self.views[view].get("dimensions", []) if d.get("primary_key") == "yes"), None)
            return f"COUNT(DISTINCT {self._dim_sql(view, pk)})" if pk else "COUNT(*)"
        if t == "count_distinct":
            return f"COUNT(DISTINCT {inner})"
        if t in ("sum", "average", "min", "max"):
            return f"{ {'sum': 'SUM', 'average': 'AVG', 'min': 'MIN', 'max': 'MAX'}[t]}({inner})"
        if t == "number":
            return inner
        raise ValueError(f"measure type {t} not supported")

    def sql(self, explore: str, fields: list[str], sorts: list[str] | None = None,
            filters: dict[str, str] | None = None, element_filters: dict[str, str] | None = None) -> str:
        e = self.explores[explore]
        base = e.get("view_name") or e["name"]
        table = lambda v: self.views[v]["sql_table_name"].strip().rstrip(";").strip()  # noqa: E731
        select, group, used_views = [], [], {base}
        for i, f in enumerate(fields, 1):
            view, name = f.split(".")
            used_views.add(view)
            kind, spec = self._view_fields(view)[name]
            expr = self._dim_sql(view, spec) if kind == "dimension" else self._measure_sql(view, spec)
            select.append(f'{expr} AS "{f}"')
            if kind == "dimension":
                group.append(str(i))
        joins = []
        for j in e.get("joins", []):
            if j["name"] in used_views or any(j["name"] in (flt.split(".")[0]) for flt in (filters or {})):
                on = re.sub(r"\$\{(\w+)\.(\w+)\}", lambda m: self._dim_sql(m.group(1), self._view_fields(m.group(1))[m.group(2)][1]),
                            j["sql_on"].strip().rstrip(";").strip())
                joins.append(f"LEFT JOIN {table(j['name'])} AS {j['name']} ON {on}")
        where = []
        for f, value in (filters or {}).items():
            view, name = f.split(".")
            where.append(f"{self._dim_sql(view, self._view_fields(view)[name][1])} = {value}")
        for f, expr in (element_filters or {}).items():  # LookML filter expressions: only -NULL / NULL here
            view, name = f.split(".")
            col = self._dim_sql(view, self._view_fields(view)[name][1])
            if expr.strip().upper() == "-NULL":
                where.append(f"{col} IS NOT NULL")
            elif expr.strip().upper() == "NULL":
                where.append(f"{col} IS NULL")
            else:
                raise ValueError(f"filter expression {expr!r} not supported")
        sql = f"SELECT {', '.join(select)}\nFROM {table(base)} AS {base}\n" + "\n".join(joins)
        if where:
            sql += "\nWHERE " + " AND ".join(where)
        if group:
            sql += "\nGROUP BY " + ", ".join(group)
        if sorts:
            sql += "\nORDER BY " + ", ".join(f'"{s.split()[0]}"' + (" DESC" if s.endswith(" desc") else "") for s in sorts)
        return sql

    def run(self, explore: str, fields: list[str], sorts=None, filters=None, element_filters=None,
            path: Path = WAREHOUSE) -> pd.DataFrame:
        con = duckdb.connect(str(path), read_only=True)
        try:
            return con.execute(self.sql(explore, fields, sorts, filters, element_filters)).df()
        finally:
            con.close()
