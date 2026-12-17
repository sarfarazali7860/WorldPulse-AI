"""Agent 4: heuristic ranking, and topics within the collected articles."""
import re
from collections import defaultdict
from datetime import datetime, timezone

from utils.helpers import STOPWORDS, parse_date, tokens

WEIGHTS = {"recency": 35, "relevance": 25, "coverage": 20, "importance": 10, "evidence": 10}
IMPORTANT_TERMS = set("""war conflict ceasefire election earthquake flood climate economy inflation
pandemic outbreak attack sanctions summit court crisis parliament government disaster""".split())
METHOD = (
    "Score out of 100 = recency (35, halves every 12 hours; 0 if undated) + relevance to your search or "
    "category (25) + number of publishers covering the story (20) + public-interest keywords (10) + "
    "amount of supplied text (10). It is a sorting heuristic, not a measure of real-world importance."
)


def score(article, query="", now=None):
    now = now or datetime.now(timezone.utc)
    date = parse_date(article.get("published"))
    recency = 0.5 ** (max(0, (now - date).total_seconds()) / 43200) if date else 0.0
    words = tokens(f"{article['title']} {article.get('description', '')}")
    wanted = tokens(query)
    if wanted:
        relevance = len(wanted & words) / len(wanted)
    else:
        relevance = 1.0 if article.get("category") not in ("", "Search") else 0.5
    parts = {
        "recency": recency, "relevance": relevance,
        "coverage": min(article.get("coverage", 1) - 1, 3) / 3,
        "importance": min(len(words & IMPORTANT_TERMS), 2) / 2,
        "evidence": min(len(article.get("description", "").split()) / 30, 1.0),
    }
    return round(sum(WEIGHTS[k] * v for k, v in parts.items()), 1)


def rank(articles, query="", now=None):
    scored = [{**a, "score": score(a, query, now)} for a in articles]
    return sorted(scored, key=lambda a: -a["score"])


def top_stories(ranked, limit):
    """One article per story, so duplicates of the same event do not fill the list."""
    seen, result = set(), []
    for article in ranked:
        key = article.get("story_id", article["id"])
        if key not in seen:
            seen.add(key)
            result.append(article)
    return result[:limit]


def trending_topics(articles, limit=10, minimum=2):
    """Words and capitalised phrases that appear in several collected headlines."""
    found, labels = defaultdict(dict), {}
    for article in articles:
        title = article["title"].replace("’", "'")
        phrases = re.findall(r"\b[A-Z][\w'-]+(?: [A-Z][\w'-]+)+", title)
        words = re.findall(r"\b[^\W\d_][\w'-]{2,}", title)
        for term in phrases + words:
            term = re.sub(r"'s\b", "", term)
            parts = term.split()
            while parts and parts[0].lower() in STOPWORDS:
                parts = parts[1:]
            key = " ".join(parts).lower()
            if len(key) < 3 or key in STOPWORDS:
                continue
            found[key][article["id"]] = article
            labels.setdefault(key, " ".join(parts))
    ordered = sorted(found.items(), key=lambda kv: (-len(kv[1]), -len(kv[0].split()), kv[0]))
    topics = []
    for key, items in ordered:
        ids = set(items)
        if len(ids) < minimum or any(ids <= t["ids"] and set(key.split()) & set(t["key"].split())
                                     for t in topics):
            continue
        dates = sorted(a["published"] for a in items.values() if a.get("published"))
        topics.append({"key": key, "topic": labels[key][0].upper() + labels[key][1:], "ids": ids,
                       "count": len(ids), "articles": list(items.values()),
                       "latest": dates[-1] if dates else ""})
        if len(topics) == limit:
            break
    return topics
