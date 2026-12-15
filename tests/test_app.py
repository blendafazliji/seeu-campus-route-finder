"""The Streamlit interface runs on the shared package (smoke test with Streamlit's AppTest)."""
import os

import pytest

st_testing = pytest.importorskip("streamlit.testing.v1")
APP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend", "app.py")


def test_app_finds_default_route():
    """The app starts, finds Main entrance → 305 and recommends the A* route of 245 m."""
    at = st_testing.AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception
    html = " ".join(m.value for m in at.markdown)
    assert "Recommended route · A*" in html and "245 m" in html


def test_app_warns_for_same_start_and_destination():
    """Choosing the same start and destination shows a warning instead of an error."""
    at = st_testing.AppTest.from_file(APP, default_timeout=60).run()
    at.selectbox[1].set_value("J01").run()
    assert not at.exception
    assert any("already there" in w.value for w in at.warning)


def test_app_closed_walkway_changes_route():
    """Closing 814 – Roundabout in the app changes the recommended route to 367 m."""
    at = st_testing.AppTest.from_file(APP, default_timeout=60).run()
    label = next(o for o in at.multiselect[0].options if o.startswith("814") and "Roundabout" in o)
    at.multiselect[0].set_value([label]).run()
    assert not at.exception
    html = " ".join(m.value for m in at.markdown)
    assert "367 m" in html


def test_app_nearest_go_sets_destination():
    """Pressing "Go" next to the nearest parking makes it the destination."""
    at = st_testing.AppTest.from_file(APP, default_timeout=60).run()
    at.button(key="go_P01").click().run()
    assert not at.exception
    assert at.selectbox(key="goal").value == "P01"
