"""RSS/Atom collection. Feeds give headlines and short descriptions, not full articles."""
import logging
from concurrent.futures import ThreadPoolExecutor

import feedparser
import requests

from config import HTTP_TIMEOUT
from services.news_service import NewsError, normalize

log = logging.getLogger("worldpulse.rss")
MAX_BYTES = 3_000_000
HEADERS = {"User-Agent": "WorldPulseAI/2.0 (RSS reader)"}


def _image_of(entry):
    for key in ("media_content", "media_thumbnail", "enclosures"):
        for item in entry.get(key) or []:
            url = item.get("url") or item.get("href")
            kind = item.get("type") or item.get("medium") or "image"
            if url and "image" in kind:
                return url
    return ""


def parse_feed(raw, publisher, category, country="", limit=15):
    parsed = feedparser.parse(raw)
    if parsed.bozo and not parsed.entries:
        raise NewsError(f"{publisher}: feed could not be read.")
    records = [normalize(
        e.get("title"), e.get("link"), publisher, e.get("summary"),
        e.get("published_parsed") or e.get("updated_parsed"), _image_of(e), "",
        category, country, "RSS") for e in parsed.entries[:limit]]
    return [r for r in records if r]


def fetch_feed(publisher, url, category, country="", session=requests):
    try:
        response = session.get(url, headers=HEADERS, timeout=HTTP_TIMEOUT)
        response.raise_for_status()
    except requests.RequestException as exc:
        log.warning("Feed failed for %s: %s", publisher, type(exc).__name__)
        raise NewsError(f"{publisher}: feed unavailable.") from None
    return parse_feed(response.content[:MAX_BYTES], publisher, category, country)


def fetch_many(feeds, category, country=""):
    """Fetch feeds in parallel. Returns (articles, error_messages)."""
    def one(feed):
        try:
            return fetch_feed(feed[0], feed[1], category, country), None
        except NewsError as exc:
            return [], str(exc)
        except Exception as exc:  # one broken feed must not stop the others
            log.error("Unexpected feed error for %s: %s", feed[0], type(exc).__name__)
            return [], f"{feed[0]}: feed could not be processed."

    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(one, feeds))
    return ([a for items, _ in results for a in items], [e for _, e in results if e])
