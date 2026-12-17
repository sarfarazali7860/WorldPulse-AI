"""Starts the real Streamlit app with news collection mocked (fictional sample items)."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from tests.fakes import article

APP = str(Path(__file__).resolve().parent.parent / "app.py")
ITEMS = [article("Example City opens river bridge", "Alpha", "alpha.example.com", "A sample bridge story."),
         article("Sample <b>markets</b> steady [click](http://x.example)", "Beta", "beta.example.org")]


@pytest.fixture
def app(monkeypatch):
    import streamlit as st
    from agents import research_agent
    st.cache_data.clear()
    st.cache_resource.clear()
    monkeypatch.setattr(research_agent, "fetch_many", lambda *a: (ITEMS, []))
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception
    return at


@pytest.mark.parametrize("page", ["Overview", "Latest News", "AI Briefing", "Fact Check",
                                  "Trending Topics", "Saved Articles", "About Project"])
def test_every_page_renders(app, page):
    app.sidebar.radio[0].set_value(page).run()
    assert not app.exception


def test_missing_key_fallback_and_state_isolation(app):
    app.sidebar.radio[0].set_value("AI Briefing").run()
    next(b for b in app.button if "Analyze with AI" in b.label).click().run()
    assert any("Publisher Description" in m.value for m in app.markdown)
    box = app.selectbox(key="brief_select")
    other = next(a["id"] for a in ITEMS if a["id"] != box.value)
    box.set_value(other).run()
    assert not any("Publisher Description" in m.value for m in app.markdown)
    app.sidebar.radio[0].set_value("Fact Check").run()
    assert not any("Publisher Description" in m.value for m in app.markdown)


def test_save_and_remove(app):
    next(b for b in app.button if "Save" in b.label).click().run()
    app.sidebar.radio[0].set_value("Saved Articles").run()
    remove = [b for b in app.button if b.label == "Remove"]
    assert len(remove) == 1
    remove[0].click().run()
    assert any("Nothing saved" in i.value for i in app.info)


def test_category_and_country_change(app):
    app.sidebar.selectbox[1].set_value("Sports").run()
    app.sidebar.selectbox[0].set_value("Pakistan").run()
    assert not app.exception


def test_analyze_button_opens_that_article(app):
    buttons = [b for b in app.button if "Analyze" in b.label]
    target = buttons[-1].key.rsplit("_", 1)[1]
    buttons[-1].click().run()
    assert app.session_state["page"] == "AI Briefing"
    assert app.selectbox(key="brief_select").value == target
