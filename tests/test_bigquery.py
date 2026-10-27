"""Every dbt model translates to valid BigQuery SQL that gives the same rows back."""
from bml import bigquery_compat, pipeline


def test_all_models_translate(built):
    assert pipeline.dbt(["compile"])["success"]
    res = bigquery_compat.check()
    assert len(res) == 25
    assert (res["status"] == "ok").all(), res[res.status != "ok"]
    assert res.loc[res.model == "kpi_sales_monthly", "fixes"].iloc[0] == "DATE_TRUNC on DATE"


def test_dbt_unit_tests_ran(built):
    kinds = pipeline.summarise_dbt(built["build"])
    assert kinds["unit_test"].get("pass") == 3
