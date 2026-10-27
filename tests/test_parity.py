"""Parity gate on the sample: correct KPIs match, the three planted defects are caught and their explanation proven."""
import pandas as pd

from bml import parity, pipeline


def test_gate_has_no_unexplained_kpi(built):
    summary, _ = parity.run(pipeline.run_legacy_reports())
    assert (summary["status"] != "unexplained").all(), summary[summary.status == "unexplained"]
    status = dict(zip(summary["kpi"], summary["status"]))
    assert status["net_sales"] == "match" and status["territory_net_sales"] == "match"
    assert status["freight"] == "explained" and status["scrap_rate"] == "explained"
    assert summary.loc[summary.status == "explained", "explanation_proven"].all()


def test_gate_fails_when_the_new_model_is_wrong(built, tmp_path):
    """Change one figure in a legacy result: the KPI must become unexplained."""
    reports = pipeline.run_legacy_reports()
    r = reports["R04"].copy()
    r.loc[r.index[0], "actual_cost"] = float(r.loc[r.index[0], "actual_cost"]) + 100
    reports["R04"] = r
    summary, _ = parity.run(reports)
    assert summary.set_index("kpi").loc["actual_cost", "status"] == "unexplained"


def test_freight_overcount_matches_lines_per_order(built):
    """The legacy freight equals the real freight weighted by the number of lines of each order."""
    legacy = pipeline.run_legacy_reports()["R01"]["freight"].astype(float).sum()
    real = pipeline.query("select sum(freight) from staging.stg_erp__sales_order_headers").iloc[0, 0]
    weighted = pipeline.query("""select sum(h.freight * n) from staging.stg_erp__sales_order_headers h
        join (select sales_order_id, count(*) n from staging.stg_erp__sales_order_lines group by 1) l using (sales_order_id)""").iloc[0, 0]
    assert abs(legacy - float(weighted)) < 0.05 and legacy > 2 * float(real)
