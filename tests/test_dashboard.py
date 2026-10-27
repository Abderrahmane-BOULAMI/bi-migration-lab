"""The dashboard renders every tab without exception."""
from streamlit.testing.v1 import AppTest


def test_dashboard_runs(built):
    at = AppTest.from_file("../app/dashboard.py", default_timeout=180).run()
    assert not at.exception
    assert len(at.tabs) == 4
