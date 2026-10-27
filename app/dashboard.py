"""Dashboard preview and migration cockpit.

The Sales and Production tabs are rendered from the LookML dashboard files in looker/dashboards: each element's
type, fields, sorts and filters are read from the file and compiled to SQL by bml/lookml_query.py. Nothing is
re-coded here, so what you see is what the LookML defines.

    streamlit run app/dashboard.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import altair as alt
import lkml
import pandas as pd
import streamlit as st
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from bml import style  # noqa: E402
from bml.config import LOOKER_DIR, RESULTS, WAREHOUSE  # noqa: E402
from bml.lookml_query import Compiler  # noqa: E402

st.set_page_config(page_title="BI migration lab", page_icon="◆", layout="wide")

CSS = f"""
<style>
.block-container {{padding-top: 1.6rem; max-width: 1320px;}}
.hero {{background: linear-gradient(120deg, {style.INK} 0%, #1b3440 60%, {style.NEW} 100%); border-radius: 14px;
        padding: 26px 32px; color: #f3efe6; margin-bottom: 14px;}}
.hero .kicker {{color: {style.BRASS}; letter-spacing: .22em; font-size: 12px; font-weight: 700;}}
.hero h1 {{font-size: 30px; margin: 6px 0 6px 0; color: #f6f1e7; font-weight: 650;}}
.hero p {{color: #d6d2c8; margin: 0; font-size: 15px; max-width: 980px;}}
.card {{background: #fff; border: 1px solid {style.GRID}; border-radius: 12px; padding: 14px 16px; height: 100%;}}
.card .v {{font-size: 27px; font-weight: 650; color: {style.INK}; line-height: 1.15;}}
.card .l {{font-size: 13px; color: {style.MUTED}; margin-top: 4px;}}
.card .s {{font-size: 12px; color: {style.BRASS}; margin-top: 2px;}}
.pill {{display:inline-block; padding: 2px 10px; border-radius: 999px; font-size: 12px; font-weight: 600;}}
.match {{background:#e3efe8; color:{style.MATCH};}} .explained {{background:#f8eecd; color:#7d6410;}}
.unexplained {{background:#f6dfdc; color:{style.DEFECT};}}
.note {{border-left: 3px solid {style.BRASS}; background: #fff; padding: 10px 14px; border-radius: 6px; margin: 6px 0;}}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


def card(value: str, label: str, sub: str = "") -> str:
    return f'<div class="card"><div class="v">{value}</div><div class="l">{label}</div>' + \
           (f'<div class="s">{sub}</div>' if sub else "") + "</div>"


@st.cache_resource
def compiler() -> Compiler:
    return Compiler()


@st.cache_data
def lookml_formats() -> dict[str, str]:
    out = {}
    for f in (LOOKER_DIR / "views").glob("*.view.lkml"):
        for v in lkml.load(f.read_text()).get("views", []):
            for m in v.get("measures", []):
                out[f"{v['name']}.{m['name']}"] = m.get("value_format_name", "")
    return out


def fmt(value, fmt_name: str) -> str:
    if value is None or pd.isna(value):
        return "–"
    v = float(value)
    if fmt_name.startswith("usd"):
        return f"${v / 1e6:,.1f}M" if abs(v) >= 1e6 else f"${v:,.0f}"
    if fmt_name.startswith("percent"):
        return f"{v * 100:.{fmt_name[-1]}f} %"
    if fmt_name.startswith("decimal"):
        return f"{v:,.1f}"
    return f"{v:,.0f}"


@st.cache_data
def run(explore: str, fields: tuple, sorts: tuple, filters: tuple, element_filters: tuple = ()) -> pd.DataFrame:
    return compiler().run(explore, list(fields), list(sorts), dict(filters), dict(element_filters))


def label(field: str) -> str:
    return field.split(".")[1].replace("_", " ")


def render_dashboard(path: Path) -> None:
    dash = yaml.safe_load(path.read_text())[0]
    formats = lookml_formats()
    st.caption(f"{dash['description']}  ·  rendered from `{path.relative_to(ROOT)}`")
    flt = (dash.get("filters") or [None])[0]
    selected = None
    if flt:
        years = run(flt["explore"], (flt["field"],), (flt["field"],), ())[flt["field"]].dropna().astype(int).tolist()
        choice = st.radio(flt["title"], ["All"] + [str(y) for y in years], horizontal=True, key=dash["dashboard"])
        selected = None if choice == "All" else choice
    elements = dash["elements"]
    singles = [e for e in elements if e["type"] == "single_value"]
    cols = st.columns(len(singles))
    for col, el in zip(cols, singles):
        filters = tuple((f, selected) for f in (el.get("listen") or {}).values()) if selected else ()
        df = run(el["explore"], tuple(el["fields"]), (), filters)
        col.markdown(card(fmt(df.iloc[0, 0], formats.get(el["fields"][0], "")), el["title"],
                          f"{choice if selected else 'all years'}"), unsafe_allow_html=True)
    charts = [e for e in elements if e["type"] != "single_value"]
    i = 0
    while i < len(charts):
        if charts[i].get("width", 12) >= 24:
            group, slots = charts[i:i + 1], [st.container()]
        else:
            group = charts[i:i + 2]
            slots = st.columns(2)
        i += len(group)
        for slot, el in zip(slots, group):
            filters = tuple((f, selected) for f in (el.get("listen") or {}).values()) if selected else ()
            df = run(el["explore"], tuple(el["fields"]), tuple(el.get("sorts", [])), filters,
                     tuple((el.get("filters") or {}).items()))
            slot.markdown(f"**{el['title']}**")
            slot.altair_chart(chart(el, df), width="stretch")


def chart(el: dict, df: pd.DataFrame) -> alt.Chart:
    formats = lookml_formats()
    safe = {f: f.replace(".", "__") for f in el["fields"]}  # Vega-Lite reads "a.b" as a nested field
    df = df.rename(columns=safe)
    fmt_of = {safe[f]: formats.get(f, "") for f in el["fields"]}
    dim, measures = safe[el["fields"][0]], [safe[f] for f in el["fields"][1:]]
    nice = lambda f: f.split("__")[1].replace("_", " ")  # noqa: E731
    if el["type"] == "looker_line":
        long = df.melt(id_vars=[dim], value_vars=measures, var_name="measure", value_name="value")
        long["measure"] = long["measure"].map(nice)
        pct = fmt_of[measures[0]].startswith("percent")
        return alt.Chart(long).mark_line(strokeWidth=2.4).encode(
            x=alt.X(f"{dim}:N", title=None, axis=alt.Axis(labelAngle=0, labelOverlap=True, labelColor=style.MUTED,
                                                         values=[v for v in long[dim].unique() if str(v).endswith(("-01", "-07"))])),
            y=alt.Y("value:Q", title=None, axis=alt.Axis(format=".0%" if pct else "$~s", labelColor=style.MUTED, gridColor=style.GRID)),
            color=alt.Color("measure:N", sort=[nice(m) for m in measures],
                            scale=alt.Scale(domain=[nice(m) for m in measures], range=[style.NEW, style.BRASS]),
                            legend=alt.Legend(orient="top", title=None)),
            tooltip=[alt.Tooltip(f"{dim}:N", title="month"), "measure", alt.Tooltip("value:Q", format=",.3f")],
        ).properties(height=300)
    if el["type"] == "looker_pie":
        return alt.Chart(df).mark_arc(innerRadius=62, cornerRadius=3).encode(
            theta=f"{measures[0]}:Q",
            color=alt.Color(f"{dim}:N", scale=alt.Scale(range=[style.NEW, style.BRASS, style.LEGACY]), legend=alt.Legend(title=None)),
            tooltip=[alt.Tooltip(f"{dim}:N", title=nice(dim)), alt.Tooltip(f"{measures[0]}:Q", format=",.0f", title=nice(measures[0]))],
        ).properties(height=260)
    m = measures[0]
    pct = fmt_of[m].startswith("percent")
    return alt.Chart(df).mark_bar(color=style.NEW, cornerRadiusEnd=3).encode(
        y=alt.Y(f"{dim}:N", sort=None, title=None, axis=alt.Axis(labelLimit=220, labelColor=style.INK, labelOverlap=False)),
        x=alt.X(f"{m}:Q", title=nice(m), axis=alt.Axis(format=".0%" if pct else "~s", labelColor=style.MUTED, gridColor=style.GRID)),
        tooltip=[alt.Tooltip(f"{dim}:N", title=nice(dim))] + [alt.Tooltip(f"{x}:Q", format=",.3f", title=nice(x)) for x in measures],
    ).properties(height=max(220, 26 * len(df)))


def migration_tab() -> None:
    summary = json.loads((RESULTS / "summary.json").read_text()) if (RESULTS / "summary.json").exists() else None
    parity = pd.read_csv(RESULTS / "parity_summary.csv") if (RESULTS / "parity_summary.csv").exists() else None
    if summary is None or parity is None:
        st.info("Run `python experiments/run_all.py` to produce the migration results.")
        return
    p, ing, bq, lk = summary["parity"], summary["ingestion"], summary["bigquery"], summary["lookml"]
    dbt_tests = summary["dbt"].get("test", {})
    c = st.columns(5)
    c[0].markdown(card(f"{p['match']} / {p['kpis']}", "KPIs identical to the legacy reports", f"{p['points_compared']:,} points compared"), unsafe_allow_html=True)
    c[1].markdown(card(f"{p['explained']}", "legacy defects found and proven", "decisions D1 to D3"), unsafe_allow_html=True)
    c[2].markdown(card(f"{ing['rerun_new_rows']}", "rows inserted by a rerun", f"{ing['rows_rejected']} rows rejected"), unsafe_allow_html=True)
    c[3].markdown(card(f"{dbt_tests.get('pass', 0)} + {summary['dbt'].get('unit_test', {}).get('pass', 0)}", "dbt data tests + unit tests passing",
                       f"{dbt_tests.get('warn', 0)} warning (cost carried forward)"), unsafe_allow_html=True)
    c[4].markdown(card(f"{bq['ok']} / {bq['models']}", "models checked for BigQuery", f"LookML: {lk['errors']} errors, measures = marts {lk['measures_equal_to_marts']}"), unsafe_allow_html=True)
    st.markdown("#### Parity gate")
    st.image(str(RESULTS / "figures" / "fig1_parity.png"), width="stretch")
    show = parity[["name", "legacy_report", "new_model", "points", "points_matching", "legacy_total", "new_total", "status", "decision"]].copy()
    st.dataframe(show, hide_index=True, width="stretch",
                 column_config={"legacy_total": st.column_config.NumberColumn(format="%.2f"),
                                "new_total": st.column_config.NumberColumn(format="%.2f")})
    st.markdown("#### The three legacy defects")
    st.image(str(RESULTS / "figures" / "fig2_defects.png"), width="stretch")
    a, b = st.columns(2)
    with a:
        st.markdown("#### Ingestion audit")
        audit = pd.read_csv(RESULTS / "load_audit.csv")
        st.dataframe(audit[audit["mode"] == "incremental"][["run_label", "table_name", "rows_in_scope", "rows_new", "rows_updated", "rows_rejected"]],
                     hide_index=True, width="stretch", height=320)
    with b:
        st.markdown("#### BigQuery check")
        st.dataframe(pd.read_csv(RESULTS / "bigquery_compat.csv")[["model", "layer", "status", "fixes", "bq_partitioned"]],
                     hide_index=True, width="stretch", height=320)


def method_tab() -> None:
    st.markdown((ROOT / "docs" / "as_is_study.md").read_text())


st.markdown("""<div class="hero"><div class="kicker">DATA ENGINEERING · BI MIGRATION</div>
<h1>BI migration lab</h1>
<p>A report-based BI on ERP tables, migrated to ingestion jobs, dbt models and a LookML semantic layer, with a parity
gate that proves every number: identical where the old report was right, explained and reproduced where it was not.</p></div>""",
            unsafe_allow_html=True)

if not WAREHOUSE.exists():
    st.warning("No warehouse yet: run `python experiments/run_all.py` first.")
    st.stop()

tabs = st.tabs(["Migration cockpit", "Sales dashboard", "Production dashboard", "As-is study"])
with tabs[0]:
    migration_tab()
with tabs[1]:
    render_dashboard(LOOKER_DIR / "dashboards" / "sales_performance.dashboard.lookml")
with tabs[2]:
    render_dashboard(LOOKER_DIR / "dashboards" / "production_performance.dashboard.lookml")
with tabs[3]:
    method_tab()
