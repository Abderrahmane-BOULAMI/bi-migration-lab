"""Static validation of the LookML project against the warehouse, without a Looker instance.

Checks:
  * every file parses (lkml for views and model, YAML for dashboards);
  * every view's sql_table_name exists in the warehouse, and every ${TABLE}.column it uses exists in that table;
  * every ${field} reference inside a view points to a field defined in the view;
  * every explore and join names an existing view, and its sql_on references existing fields;
  * every dashboard element uses an existing explore and only fields reachable from it.
A Looker instance would still run its own validator and the generated SQL; this catches broken references early.
"""
from __future__ import annotations

import re
from pathlib import Path

import duckdb
import lkml
import yaml

from .config import LOOKER_DIR, WAREHOUSE

TABLE_COL = re.compile(r"\$\{TABLE\}\.(\w+)")
FIELD_REF = re.compile(r"\$\{(\w+)\}")
VIEW_FIELD_REF = re.compile(r"\$\{(\w+)\.(\w+)\}")


def _fields(view: dict) -> set[str]:
    names = {d["name"] for d in view.get("dimensions", []) + view.get("measures", [])}
    for g in view.get("dimension_groups", []):
        names |= {f"{g['name']}_{tf}" for tf in g.get("timeframes", [])}
        names.add(g["name"])
    return names


def check(looker_dir: Path = LOOKER_DIR, path: Path = WAREHOUSE) -> dict:
    con = duckdb.connect(str(path), read_only=True)
    columns: dict[str, set[str]] = {}
    for s, t, c in con.execute("select table_schema, table_name, column_name from information_schema.columns").fetchall():
        columns.setdefault(f"{s}.{t}", set()).add(c.lower())
    con.close()

    errors: list[str] = []
    views: dict[str, dict] = {}
    for f in sorted(looker_dir.glob("views/*.view.lkml")):
        for v in lkml.load(f.read_text()).get("views", []):
            views[v["name"]] = v
    model = lkml.load((looker_dir / "bi_migration.model.lkml").read_text())

    n_fields = 0
    for name, v in views.items():
        table = v.get("sql_table_name", "").strip().rstrip(";").strip()
        if table not in columns:
            errors.append(f"view {name}: table {table} not in warehouse")
            continue
        own = _fields(v)
        n_fields += len(own)
        for field in v.get("dimensions", []) + v.get("measures", []) + v.get("dimension_groups", []):
            sql = field.get("sql", "")
            for col in TABLE_COL.findall(sql):
                if col.lower() not in columns[table]:
                    errors.append(f"{name}.{field['name']}: column {col} not in {table}")
            for ref in FIELD_REF.findall(sql):
                if ref != "TABLE" and ref not in own:
                    errors.append(f"{name}.{field['name']}: reference to unknown field {ref}")

    reachable: dict[str, set[str]] = {}
    for e in model.get("explores", []):
        base = e.get("view_name") or e.get("from") or e["name"]
        joined = [base] + [j["name"] for j in e.get("joins", [])]
        for vname in joined:
            if vname not in views:
                errors.append(f"explore {e['name']}: view {vname} does not exist")
        reachable[e["name"]] = {f"{vn}.{fld}" for vn in joined if vn in views for fld in _fields(views[vn])}
        for j in e.get("joins", []):
            for vn, fld in VIEW_FIELD_REF.findall(j.get("sql_on", "")):
                if f"{vn}.{fld}" not in reachable[e["name"]]:
                    errors.append(f"explore {e['name']} join {j['name']}: unknown field {vn}.{fld}")

    n_elements = 0
    dashboards = []
    for f in sorted(looker_dir.glob("dashboards/*.dashboard.lookml")):
        for d in yaml.safe_load(f.read_text()):
            dashboards.append(d["dashboard"])
            for flt in d.get("filters", []):
                if flt.get("field") and flt["field"] not in reachable.get(flt.get("explore"), set()):
                    errors.append(f"dashboard {d['dashboard']} filter {flt['name']}: unknown field {flt['field']}")
            for el in d.get("elements", []):
                n_elements += 1
                exp_fields = reachable.get(el.get("explore"))
                if exp_fields is None:
                    errors.append(f"dashboard {d['dashboard']} element {el['name']}: unknown explore {el.get('explore')}")
                    continue
                used = list(el.get("fields", [])) + [s.split()[0] for s in el.get("sorts", [])]
                used += list((el.get("listen") or {}).values()) + list((el.get("filters") or {}).keys())
                for fld in used:
                    if fld not in exp_fields:
                        errors.append(f"dashboard {d['dashboard']} element {el['name']}: unknown field {fld}")

    return {"views": len(views), "fields": n_fields, "explores": len(model.get("explores", [])),
            "dashboards": dashboards, "dashboard_elements": n_elements, "errors": errors}
