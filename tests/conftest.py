"""One warehouse built from the committed two-month sample, shared by every test (about 20 s)."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from bml import pipeline  # noqa: E402
from bml.config import SAMPLE_DIR, WAREHOUSE  # noqa: E402


@pytest.fixture(scope="session")
def built():
    pipeline.fresh_warehouse()
    audit = pipeline.load(SAMPLE_DIR)
    build = pipeline.dbt(["build"])
    assert build["success"], build["log"]
    return {"audit": audit, "build": build, "warehouse": WAREHOUSE}
