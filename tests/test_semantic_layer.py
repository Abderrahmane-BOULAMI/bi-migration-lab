"""LookML: references valid against the warehouse, measures equal to the parity-approved marts."""
import numpy as np
import pandas as pd

from bml import lookml_check, pipeline
from bml.lookml_query import Compiler


def test_lookml_references_are_valid(built):
    res = lookml_check.check()
    assert res["errors"] == []
    assert res["dashboard_elements"] >= 10


def test_lookml_catches_a_broken_column(built, tmp_path):
    import shutil
    from bml.config import LOOKER_DIR
    d = tmp_path / "looker"
    shutil.copytree(LOOKER_DIR, d)
    v = d / "views" / "fct_sales_order_lines.view.lkml"
    v.write_text(v.read_text().replace("${TABLE}.net_sales", "${TABLE}.revenue"))
    assert any("column revenue" in e for e in lookml_check.check(d)["errors"])


def test_lookml_measures_equal_marts(built):
    c = Compiler()
    lk = c.run("sales", ["fct_sales_order_lines.order_month", "fct_sales_order_lines.net_sales",
                         "fct_sales_order_lines.gross_margin_pct", "fct_sales_order_lines.orders"],
               ["fct_sales_order_lines.order_month"])
    mart = pipeline.query("select strftime(month_start, '%Y-%m') m, net_sales, gross_margin_pct, orders "
                          "from marts.kpi_sales_monthly order by 1")
    assert np.allclose(lk.iloc[:, 1].astype(float), mart.net_sales.astype(float))
    assert np.allclose(lk.iloc[:, 2].astype(float), mart.gross_margin_pct.astype(float))
    assert (lk.iloc[:, 3].values == mart.orders.values).all()
