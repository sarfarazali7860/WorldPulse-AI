"""Agent 1: collect, de-duplicate and group news."""
from config import COUNTRY_FEEDS, RSS_FEEDS, get_setting
from services.news_service import NewsError, fetch_gnews
from services.rss_service import fetch_many
from utils.helpers import similarity, tokens
from utils.validators import canonical_url

DUPLICATE_TITLE = 0.85   # same publisher, nearly the same headline
SAME_STORY = 0.34        # headlines that probably cover the same event


def remove_duplicates(articles):
    kept, seen = [], set()
    for article in articles:
        url = canonical_url(article["url"])
        if url in seen or any(k["publisher"] == article["publisher"]
                              and similarity(k["title"], article["title"]) >= DUPLICATE_TITLE for k in kept):
            continue
        seen.add(url)
        kept.append(article)
    return kept


def same_story(a, b):
    return similarity(a["title"], b["title"]) >= SAME_STORY and len(tokens(a["title"]) & tokens(b["title"])) >= 3


def group_stories(articles):
    """Add story_id and coverage (number of distinct publishers) to each article."""
    groups = []
    for article in articles:
        group = next((g for g in groups if same_story(g[0], article)), None)
        if group:
            group.append(article)
        else:
            groups.append([article])
    result = []
    for group in groups:
        publishers = sorted({a["publisher"] for a in group})
        result += [{**a, "story_id": group[0]["id"], "coverage": len(publishers),
                    "covered_by": publishers} for a in group]
    return result


def research(category, country="", query="", gnews_key=None):
    """Return {"articles": [...], "errors": [...], "notes": [...]}."""
    key = get_setting("GNEWS_API_KEY") if gnews_key is None else gnews_key
    articles, errors, notes = [], [], []
    if key:
        try:
            articles += fetch_gnews(key, category, country, query)
        except NewsError as exc:
            errors.append(str(exc))
    else:
        notes.append("No GNews key configured: using RSS feeds only.")

    if country:
        feeds = COUNTRY_FEEDS.get(country, {}).get(category, [])
        if not feeds:
            notes.append("No national RSS feed for this country and category"
                         + ("; results come from GNews only." if key else ". Add a GNews key or choose International."))
    else:
        feeds = RSS_FEEDS.get(category, [])
    rss_articles, rss_errors = fetch_many(feeds, category, country)
    if query:
        wanted = tokens(query) or {query.lower()}
        rss_articles = [a for a in rss_articles
                        if wanted <= tokens(f"{a['title']} {a['description']}")
                        or query.lower() in f"{a['title']} {a['description']}".lower()]
    articles += rss_articles
    errors += rss_errors
    return {"articles": group_stories(remove_duplicates(articles)), "errors": errors, "notes": notes}
