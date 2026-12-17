"""Runs the real app headlessly: every view, plus filters that leave little or no data."""
import pytest
from streamlit.testing.v1 import AppTest

from cricket import config


@pytest.fixture
def app():
    return AppTest.from_file(str(config.ROOT / "app.py"), default_timeout=30).run()


def pick(app, label, value):
    next(s for s in app.selectbox if s.label == label).select(value)
    return app.run()


def test_batter_view_shows_published_total(app):
    assert not app.exception
    assert app.metric[0].value == "776"


@pytest.mark.parametrize("view", ["Bowler", "Compare"])
def test_other_views_render(app, view):
    app.button_group[0].set_value(view)
    app.run()
    assert not app.exception


@pytest.mark.parametrize("label,value", [
    ("Against", "RR"),                      # a batter never faces his own team
    ("Venue", "Eden Gardens, Kolkata"),
    ("Matches", 5),
    ("Batter", "Harshal Patel"),            # tailender, hardly any balls
])
def test_thin_filters_do_not_crash(app, label, value):
    pick(app, label, value)
    assert not app.exception
