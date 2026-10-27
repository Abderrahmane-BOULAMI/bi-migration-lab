"""Paths and shared settings."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTRACT = ROOT / "contracts" / "erp_sources.yml"
MANIFEST = ROOT / "data" / "manifest.json"
RAW_DIR = ROOT / "data" / "raw"
SAMPLE_DIR = ROOT / "data" / "sample"
WAREHOUSE = ROOT / "warehouse" / "bi.duckdb"
LEGACY_DIR = ROOT / "legacy"
DBT_DIR = ROOT / "dbt"
LOOKER_DIR = ROOT / "looker"
RESULTS = ROOT / "results"
FIGURES = RESULTS / "figures"
DOCS = ROOT / "docs"
KPIS = ROOT / "semantic" / "kpis.yml"

# The first load sees the source as it was at the end of 2024; the second load picks up the changes since.
INITIAL_AS_OF = "2024-12-31 23:59:59"


def snake(name: str) -> str:
    """SalesOrderHeader -> sales_order_header."""
    out = ""
    for i, ch in enumerate(name):
        if ch.isupper() and i and (not name[i - 1].isupper() or (i + 1 < len(name) and name[i + 1].islower())):
            out += "_"
        out += ch.lower()
    return out
