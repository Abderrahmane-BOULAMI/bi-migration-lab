"""Run the whole migration study and write results/, figures and generated docs.

    python experiments/run_all.py            # full ERP extract (downloaded and checksummed, ~42 MB)
    python experiments/run_all.py --sample   # committed two-month sample, used by CI
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from bml import bigquery_compat, lookml_check, parity, pipeline, style  # noqa: E402
from bml.config import DOCS, FIGURES, KPIS, LEGACY_DIR, RESULTS  # noqa: E402
from bml.data import source_dir  # noqa: E402
from bml.lookml_query import Compiler  # noqa: E402

import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import ListedColormap  # noqa: E402


def lookml_consistency() -> list[dict]:
    """LookML measures, compiled to SQL, against the parity-approved KPI marts."""
    c = Compiler()
    checks = [
        ("sales", "fct_sales_order_lines.order_month", "kpi_sales_monthly",
         {"net_sales": "net_sales", "gross_margin": "gross_margin", "freight": "freight", "orders": "orders",
          "units": "units"}),
        ("production", "fct_work_orders.end_month", "kpi_production_monthly",
         {"work_orders": "work_orders", "scrap_rate": "scrap_rate", "on_time_rate": "on_time_rate",
          "units_scrapped": "units_scrapped"}),
        ("operations", "fct_work_order_operations.actual_end_month", "kpi_operations_cost_monthly",
         {"operations": "operations", "planned_cost": "planned_cost", "actual_cost": "actual_cost",
          "resource_hours": "resource_hours"}),
    ]
    out = []
    for explore, month_field, model, measures in checks:
        view = month_field.split(".")[0]
        lk = c.run(explore, [month_field] + [f"{view}.{m}" for m in measures], [month_field])
        lk = lk.rename(columns={month_field: "month"})
        mart = pipeline.query(f"select strftime(month_start, '%Y-%m') as month, * exclude (month_start) from marts.{model}")
        m = lk.merge(mart, on="month", how="outer")
        for lk_name, mart_col in measures.items():
            a = pd.to_numeric(m[f"{view}.{lk_name}"]).astype(float)
            b = pd.to_numeric(m[mart_col]).astype(float)
            out.append({"explore": explore, "measure": f"{view}.{lk_name}", "mart": f"{model}.{mart_col}",
                        "months": len(m), "equal": bool(np.allclose(a, b, rtol=1e-9, atol=1e-6))})
    return out


def figures(summary: pd.DataFrame, detail: pd.DataFrame, reports: dict, audit: pd.DataFrame) -> None:
    style.apply()
    FIGURES.mkdir(parents=True, exist_ok=True)

    # 1. parity matrix
    kpis = summary["kpi"].tolist()
    d = detail[detail["key_0"].isna()] if "key_0" in detail else detail
    months = sorted(d["month"].dropna().unique())
    grid = np.full((len(kpis), len(months)), np.nan)
    status_of = dict(zip(summary["kpi"], summary["status"]))
    for i, k in enumerate(kpis):
        sub = detail[detail["kpi"] == k]
        if "key_0" in sub and sub["key_0"].notna().any():  # territory KPIs: a month matches if every territory does
            sub = sub.groupby("month", as_index=False)["match"].all()
        for _, r in sub.iterrows():
            if r["month"] in months:
                j = months.index(r["month"])
                grid[i, j] = 0 if r["match"] else (1 if status_of[k] == "explained" else 2)
    fig, ax = plt.subplots(figsize=(13, 5.6))
    cmap = ListedColormap([style.MATCH, style.EXPLAINED, style.DEFECT])
    ax.imshow(np.ma.masked_invalid(grid), aspect="auto", cmap=cmap, vmin=0, vmax=2, interpolation="nearest")
    ax.set_yticks(range(len(kpis)))
    names = dict(zip(summary["kpi"], summary["name"]))
    ax.set_yticklabels([f"{names[k]}  ·  {summary.set_index('kpi').loc[k, 'legacy_report']}" for k in kpis])
    ticks = [i for i, m in enumerate(months) if m.endswith(("-01", "-07"))]
    ax.set_xticks(ticks)
    ax.set_xticklabels([months[i] for i in ticks], rotation=0, fontsize=8.5)
    ax.grid(False)
    ax.set_xticks(np.arange(-.5, len(months), 1), minor=True)
    ax.set_yticks(np.arange(-.5, len(kpis), 1), minor=True)
    ax.grid(which="minor", color=style.PAPER, linewidth=1.2)
    ax.tick_params(which="minor", length=0)
    for i, k in enumerate(kpis):
        st = status_of[k]
        lbl = {"match": "match", "explained": "explained · " + str(summary.set_index("kpi").loc[k, "decision"]),
               "unexplained": "UNEXPLAINED"}[st]
        ax.text(len(months) + 0.6, i, lbl, va="center", fontsize=8.5,
                color={"match": style.MATCH, "explained": "#8a6d12", "unexplained": style.DEFECT}[st], fontweight="bold")
    ax.set_xlim(-0.5, len(months) + 6)
    n_match = int((summary["status"] == "match").sum())
    style.title(fig, "Parity gate: every legacy KPI against the new stack, month by month",
                f"{n_match} of {len(kpis)} KPIs match to the cent on every month; the other "
                f"{len(kpis) - n_match} differ because of legacy defects, each explanation proven by recomputing the legacy figure")
    fig.tight_layout(rect=style.rect(fig))
    fig.savefig(FIGURES / "fig1_parity.png", dpi=170)
    plt.close(fig)

    # 2. the three legacy defects
    r01 = reports["R01"].copy()
    r03 = reports["R03"].copy()
    new_s = pipeline.query("select strftime(month_start, '%Y-%m') as month, freight, gross_margin from marts.kpi_sales_monthly order by 1")
    new_p = pipeline.query("select strftime(month_start, '%Y-%m') as month, scrap_rate from marts.kpi_production_monthly order by 1")
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.6))
    for ax, (df_l, df_n, col, ttl, scale, unit) in zip(axes, [
        (r01, new_s, "freight", "D1 · Freight counted once per order line", 1e6, "M"),
        (r01, new_s, "gross_margin", "D2 · Margin at today's standard cost", 1e6, "M"),
        (r03, new_p, "scrap_rate", "D3 · Scrap rate as an average of ratios", 0.01, "%"),
    ]):
        m = df_l[["month", col]].merge(df_n[["month", col]], on="month", suffixes=("_legacy", "_new"))
        x = np.arange(len(m))
        ax.plot(x, m[f"{col}_legacy"].astype(float) / scale, color=style.LEGACY, label="legacy report", linewidth=2.2)
        ax.plot(x, m[f"{col}_new"].astype(float) / scale, color=style.NEW, label="new stack", linewidth=2.2)
        step = max(1, len(m) // 6)
        ax.set_xticks(x[::step])
        ax.set_xticklabels(m["month"].iloc[::step], fontsize=8)
        ax.set_title(ttl)
        ax.set_ylabel(unit)
        ax.legend(loc="upper left")
    style.title(fig, "Three legacy defects the parity gate caught",
                "Legacy figure (grey) against the new model (teal); each gap is reproduced exactly by applying the legacy rule to the new model")
    fig.tight_layout(rect=style.rect(fig))
    fig.savefig(FIGURES / "fig2_defects.png", dpi=170)
    plt.close(fig)

    # 3. incremental loads
    tx = audit[audit["mode"] == "incremental"].copy()
    fig, ax = plt.subplots(figsize=(11, 4.2))
    tables = tx["table_name"].unique().tolist()
    labels = ["initial", "delta", "rerun"]
    colors = [style.NEW, style.BRASS, style.LEGACY]
    w = 0.26
    for i, lab in enumerate(labels):
        sub = tx[tx["run_label"] == lab].set_index("table_name").reindex(tables)
        bars = ax.bar(np.arange(len(tables)) + (i - 1) * w, sub["rows_new"], w, color=colors[i], label=f"{lab}: new rows")
        for b, v in zip(bars, sub["rows_new"]):
            ax.text(b.get_x() + b.get_width() / 2, b.get_height(), f"{int(v):,}", ha="center", va="bottom", fontsize=7.5, color=style.MUTED)
    ax.set_xticks(range(len(tables)))
    ax.set_xticklabels(tables)
    ax.set_ylabel("rows")
    ax.legend()
    rerun_new = int(tx[tx["run_label"] == "rerun"]["rows_new"].sum())
    style.title(fig, "Incremental ingestion: initial load, delta, then a rerun",
                f"Watermark on the source change date, upsert on the primary key; the rerun inserts {rerun_new} new rows")
    fig.tight_layout(rect=style.rect(fig))
    fig.savefig(FIGURES / "fig3_ingestion.png", dpi=170)
    plt.close(fig)

    # 4. business view from the new stack
    s = pipeline.query("select month_start, net_sales, gross_margin_pct from marts.kpi_sales_monthly order by 1")
    p = pipeline.query("select month_start, on_time_rate from marts.kpi_production_monthly order by 1")
    sc = pipeline.query("select scrap_reason, sum(scrapped_qty) as units from marts.fct_work_orders "
                        "where scrap_reason is not null group by 1 order by 2 desc limit 8")
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.4), gridspec_kw={"width_ratios": [1.3, 1.1, 1]})
    ax = axes[0]
    ax.bar(s["month_start"], s["net_sales"].astype(float) / 1e6, width=20, color=style.NEW)
    ax.set_title("Net sales by month (M)")
    ax2 = ax.twinx()
    ax2.plot(s["month_start"], s["gross_margin_pct"].astype(float) * 100, color=style.BRASS, linewidth=1.8)
    ax2.set_ylabel("gross margin %", color=style.BRASS)
    ax2.grid(False)
    ax = axes[1]
    ax.plot(p["month_start"], p["on_time_rate"].astype(float) * 100, color=style.NEW)
    ax.axhline(float(p["on_time_rate"].mean()) * 100, color=style.LEGACY, linestyle="--", linewidth=1)
    ax.set_title("Work orders completed on time (%)")
    ax.set_ylim(0, 100)
    ax = axes[2]
    ax.barh(sc["scrap_reason"][::-1], sc["units"][::-1], color=style.DEFECT)
    ax.set_title("Units scrapped by reason (top 8)")
    for a in axes[:2]:
        a.xaxis.set_major_locator(mdates.YearLocator())
        a.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
        a.tick_params(axis="x", labelsize=8)
    style.title(fig, "What the new marts show", "Computed from the dbt marts that passed the parity gate")
    fig.tight_layout(rect=style.rect(fig))
    fig.savefig(FIGURES / "fig4_business.png", dpi=170)
    plt.close(fig)


def write_docs(summary: pd.DataFrame, kpis: dict) -> None:
    lines = ["# KPI dictionary", "",
             "Generated from [`semantic/kpis.yml`](../semantic/kpis.yml) by `experiments/run_all.py`.", "",
             "| KPI | Definition | Legacy source | New source | Tolerance |", "|---|---|---|---|---|"]
    for k in kpis["kpis"]:
        tol = k.get("abs_tolerance", kpis["defaults"]["abs_tolerance"])
        lines.append(f"| {k['name']} | {k['definition']} | {k['legacy']['report']} `{k['legacy']['column']}` | "
                     f"`{k['new']['model']}.{k['new']['column']}` | {tol} |")
    (DOCS / "kpi_dictionary.md").write_text("\n".join(lines) + "\n")

    fmt = lambda v: f"{v:,.2f}" if abs(v) >= 1 else f"{v:.6f}"  # noqa: E731
    lines = ["# Parity report", "",
             "Generated by `experiments/run_all.py`: every legacy report run unchanged on the raw schema, against the "
             "new dbt marts, month by month (and territory by territory for R02).", "",
             "| KPI | Report | Points | Matching | Legacy total | New total | Status |", "|---|---|---:|---:|---:|---:|---|"]
    for _, r in summary.iterrows():
        st = r["status"] + (f" ({r['decision']}, proven)" if r["status"] == "explained" else "")
        lines.append(f"| {r['name']} | {r['legacy_report']} | {r['points']} | {r['points_matching']} | "
                     f"{fmt(r['legacy_total'])} | {fmt(r['new_total'])} | {st} |")
    lines += ["", "Totals of rates (scrap, on-time) are sums of monthly values and only serve as a checksum.", "",
              "## Decisions", ""]
    for k in kpis["kpis"]:
        if k.get("decision"):
            dec = k["decision"]
            lines += [f"### {dec['id']} · {k['name']}: {dec['verdict']}", "", " ".join(dec["explanation"].split()), "",
                      "Proof: the query below applies the legacy rule to the new model and gives back the legacy "
                      "figure for every month.", "", "```sql", dec["reproduce_legacy"].strip(), "```", ""]
    (DOCS / "parity_report.md").write_text("\n".join(lines))


def main(sample: bool) -> dict:
    t0 = time.time()
    out_dir = RESULTS / "sample" if sample else RESULTS
    out_dir.mkdir(parents=True, exist_ok=True)
    src = source_dir(sample)
    pipeline.fresh_warehouse()
    audit = pipeline.load(src)
    audit.to_csv(out_dir / "load_audit.csv", index=False)

    build = pipeline.dbt(["build"])
    if not build["success"]:
        print(build["log"])
        raise SystemExit("dbt build failed")
    dbt_counts = pipeline.summarise_dbt(build)
    pipeline.dbt(["docs", "generate"])

    reports = pipeline.run_legacy_reports()
    (out_dir / "legacy").mkdir(exist_ok=True)
    for rid, df in reports.items():
        df.to_csv(out_dir / "legacy" / f"{rid}.csv", index=False)

    kpis = yaml.safe_load(KPIS.read_text())
    summary, detail = parity.run(reports, kpis=kpis)
    summary.to_csv(out_dir / "parity_summary.csv", index=False)
    detail.to_csv(out_dir / "parity_detail.csv", index=False)

    bq = bigquery_compat.check()
    bq.to_csv(out_dir / "bigquery_compat.csv", index=False)
    lk = lookml_check.check()
    cons = lookml_consistency()
    (out_dir / "lookml_check.json").write_text(json.dumps({**lk, "consistency_with_marts": cons}, indent=2))

    if not sample:
        figures(summary, detail, reports, audit)
        write_docs(summary, kpis)

    tx = audit[audit["mode"] == "incremental"]
    q = pipeline.query
    facts = q("""select
        (select count(*) from marts.fct_sales_order_lines) as order_lines,
        (select count(distinct sales_order_id) from marts.fct_sales_order_lines) as orders,
        (select count(*) from marts.fct_work_orders) as work_orders,
        (select count(*) from marts.fct_work_order_operations) as operations,
        (select avg(case when is_on_time then 0.0 else 1.0 end) from marts.fct_work_orders) as late_share,
        (select avg(case when is_on_time then null else days_late end) from marts.fct_work_orders) as avg_days_late,
        (select count(*) from marts.fct_sales_order_lines where cost_source = 'carried_forward') as cost_carried_forward_lines,
        (select count(distinct product_id) from marts.fct_sales_order_lines where cost_source = 'carried_forward') as cost_carried_forward_products
    """).iloc[0].to_dict()
    s_idx = summary.set_index("kpi")
    out = {
        "data": "sample" if sample else "full",
        "dbt": dbt_counts,
        "ingestion": {
            "tables": int(audit["table_name"].nunique()),
            "rows_rejected": int(audit["rows_rejected"].sum()),
            "initial_new_rows": int(tx[tx.run_label == "initial"]["rows_new"].sum()),
            "delta_new_rows": int(tx[tx.run_label == "delta"]["rows_new"].sum()),
            "rerun_new_rows": int(tx[tx.run_label == "rerun"]["rows_new"].sum()),
        },
        "parity": {
            "kpis": len(summary), "match": int((summary.status == "match").sum()),
            "explained": int((summary.status == "explained").sum()),
            "unexplained": int((summary.status == "unexplained").sum()),
            "points_compared": int(summary["points"].sum()),
            "freight_legacy_over_real": float(s_idx.loc["freight", "legacy_total"] / s_idx.loc["freight", "new_total"]),
            "margin_legacy": float(s_idx.loc["gross_margin", "legacy_total"]),
            "margin_new": float(s_idx.loc["gross_margin", "new_total"]),
        },
        "bigquery": {"models": len(bq), "ok": int((bq.status == "ok").sum()),
                     "typed_rewrites": int((bq.fixes != "").sum())},
        "lookml": {"views": lk["views"], "fields": lk["fields"], "explores": lk["explores"],
                   "dashboard_elements": lk["dashboard_elements"], "errors": len(lk["errors"]),
                   "measures_equal_to_marts": f"{sum(c['equal'] for c in cons)}/{len(cons)}"},
        "facts": {k: (int(v) if float(v).is_integer() else float(v)) for k, v in facts.items()},
        "runtime_s": round(time.time() - t0, 1),
    }
    if not sample:
        prod = q("select sum(scrapped_qty) * 1.0 / sum(order_qty) as scrap, (select avg(scrapped_qty * 1.0 / order_qty) from marts.fct_work_orders) as scrap_avg_of_ratios from marts.fct_work_orders").iloc[0]
        out["facts"]["scrap_rate"] = float(prod["scrap"])
        out["facts"]["scrap_rate_average_of_ratios"] = float(prod["scrap_avg_of_ratios"])
    (out_dir / "summary.json").write_text(json.dumps(out, indent=2, default=str))
    print(json.dumps(out, indent=2, default=str))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", action="store_true", help="use the committed two-month sample")
    main(ap.parse_args().sample)
