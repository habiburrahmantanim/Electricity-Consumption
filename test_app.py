from streamlit.testing.v1 import AppTest


def test_dashboard_renders():
    at = AppTest.from_file("app.py", default_timeout=15).run()
    assert not at.exception
    assert len(at.metric) == 4
    assert len(at.dataframe) == 1
