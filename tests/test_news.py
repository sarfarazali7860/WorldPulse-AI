from unittest.mock import Mock

import pytest
import requests

from agents import ranking_agent, research_agent
from services.news_service import NewsError, fetch_gnews
from services.rss_service import parse_feed
from tests.fakes import article
from utils.helpers import clean_text, parse_date
from utils.validators import is_safe_url

FEED = b"""<rss version="2.0"><channel><title>Example</title>
<item><title>Example bridge opens</title><link>https://example.com/a</link>
<description>&lt;p&gt;A &lt;b&gt;short&lt;/b&gt; text&lt;/p&gt;</description></item>
<item><title>Bad link</title><link>javascript:alert(1)</link></item></channel></rss>"""


def response(status=200, payload=None):
    return Mock(status_code=status, json=Mock(return_value=payload or {"articles": []}))


def test_rss_handles_missing_fields_and_bad_links():
    records = parse_feed(FEED, "Example", "World")
    assert len(records) == 1
    assert records[0]["description"] == "A short text"
    assert records[0]["published"] == "" and records[0]["image"] == ""


def test_broken_feed_raises():
    with pytest.raises(NewsError):
        parse_feed(b"not xml at all <", "Example", "World")


@pytest.mark.parametrize("url", ["javascript:alert(1)", "file:///etc/passwd", "http://localhost/x",
                                 "http://127.0.0.1", "http://10.0.0.1", "https://user:pw@example.com", None])
def test_unsafe_urls_rejected(url):
    assert not is_safe_url(url)


def test_helpers():
    assert clean_text("<script>x()</script>Hi <i>there</i>") == "Hi there"
    assert parse_date("nonsense") is None
    assert parse_date("Tue, 15 Dec 2026 10:00:00 GMT").hour == 10


def test_gnews_category_country_and_search_parameters():
    session = Mock(get=Mock(return_value=response()))
    fetch_gnews("k", "Business", "pk", session=session)
    url, kwargs = session.get.call_args
    assert url[0].endswith("top-headlines")
    assert kwargs["params"]["category"] == "business" and kwargs["params"]["country"] == "pk"
    fetch_gnews("k", "Politics", session=session)
    assert session.get.call_args[0][0].endswith("search")
    fetch_gnews("k", "World", query="bridge", session=session)
    assert session.get.call_args[1]["params"]["q"] == "bridge"


@pytest.mark.parametrize("status", [401, 403, 429, 500])
def test_gnews_errors_do_not_leak_key(status):
    session = Mock(get=Mock(return_value=response(status)))
    with pytest.raises(NewsError) as error:
        fetch_gnews("SECRET123", "World", session=session)
    assert "SECRET123" not in str(error.value)


def test_gnews_timeout():
    session = Mock(get=Mock(side_effect=requests.Timeout("apikey=SECRET123")))
    with pytest.raises(NewsError) as error:
        fetch_gnews("SECRET123", "World", session=session)
    assert "SECRET123" not in str(error.value)


def test_duplicates_and_grouping():
    a = article("Example City opens giant river bridge", "Alpha", "alpha.example.com")
    again = dict(a, url=a["url"] + "?utm_source=x")
    b = article("Giant river bridge opens in Example City", "Beta", "beta.example.org")
    records = research_agent.group_stories(research_agent.remove_duplicates([a, again, b]))
    assert len(records) == 2 and records[0]["coverage"] == 2
    assert len(ranking_agent.top_stories(ranking_agent.rank(records), 5)) == 1


def test_search_filters_rss(monkeypatch):
    items = [article("Example bridge opens", "Alpha", "alpha.example.com"),
             article("Sample football final", "Beta", "beta.example.org")]
    monkeypatch.setattr(research_agent, "fetch_many", lambda *a: (items, []))
    result = research_agent.research("World", query="bridge", gnews_key="")
    assert [x["publisher"] for x in result["articles"]] == ["Alpha"]


def test_country_without_feed_is_explained(monkeypatch):
    monkeypatch.setattr(research_agent, "fetch_many", lambda *a: ([], []))
    result = research_agent.research("Health", "jp", gnews_key="")
    assert any("No national RSS feed" in n for n in result["notes"])


def test_trending_counts_only_collected_articles():
    items = [article("Exampleland vote begins", "Alpha", "alpha.example.com"),
             article("Exampleland vote ends", "Beta", "beta.example.org"),
             article("Unrelated sample story", "Gamma", "gamma.example.net")]
    topics = ranking_agent.trending_topics(items)
    assert topics and all(t["count"] == 2 for t in topics)


def test_chart_numbers_come_from_the_articles():
    from components.charts import publisher_counts, timeline_frame
    items = [article(f"Sample story {i}", f"Pub{i}", f"p{i}.example.com",
                     published="2026-12-17T10:00:00+00:00") for i in range(7)]
    assert sum(count for _, count in publisher_counts(items)) == 7
    assert timeline_frame(items)["Articles"].sum() == 7
    assert timeline_frame([]).empty
