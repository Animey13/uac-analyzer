from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_dashboard_runs_against_repository_dataset():
    root = Path(__file__).resolve().parents[1]
    app = AppTest.from_file(str(root / "dashboard" / "app.py"), default_timeout=30).run()
    assert not app.exception
    assert any("UAC Program Analytics" in str(element.value) for element in app.title)
