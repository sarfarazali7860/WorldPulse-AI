"""GNews API client and the shared article format."""
import logging

import requests

from config import GNEWS_CATEGORY, GNEWS_QUERY, HTTP_TIMEOUT
from utils.helpers import clean_text, make_id, parse_date
from utils.validators import canonical_url, domain_of, is_safe_url

log = logging.getLogger("worldpulse.news")
BASE_URL = "https://gnews.io/api/v4/"


class NewsError(Exception):
    """A news source failed. The message is safe to show to users."""


def normalize(title, url, publisher, description="", published=None, image="", content="",
              category="", country="", provider=""):
    """Build a standard article record, or None if there is no headline or safe link."""
    title = clean_text(title, 300)
    if not title or not is_safe_url(url):
        return None
    date = parse_date(published)
    return {
        "id": make_id(canonical_url(url)),
        "title": title,
        "url": url,
        "publisher": clean_text(publisher, 80) or domain_of(url),
        "domain": domain_of(url),
        "description": clean_text(description, 1000),
        # GNews free plans return truncated content; we never treat it as the full article.
        "content": clean_text(content, 4000),
        "image": image if is_safe_url(image) else "",
        "published": date.isoformat() if date else "",
        "category": category,
        "country": country,
        "provider": provider,
    }


def fetch_gnews(api_key, category, country="", query="", session=requests):
    """Fetch up to 10 English articles. A query switches to the search endpoint."""
    params = {"lang": "en", "max": 10, "apikey": api_key}
    if country:
        params["country"] = country
    search = query or GNEWS_QUERY.get(category, "")
    if search:
        endpoint = "search"
        params.update(q=search[:200], sortby="publishedAt")
    else:
        endpoint = "top-headlines"
        params["category"] = GNEWS_CATEGORY.get(category, "general")
    try:
        response = session.get(BASE_URL + endpoint, params=params, timeout=HTTP_TIMEOUT)
    except requests.RequestException as exc:
        # Never log the exception text: it contains the URL with the API key.
        log.warning("GNews request failed: %s", type(exc).__name__)
        raise NewsError("GNews could not be reached.") from None
    if response.status_code != 200:
        log.warning("GNews returned HTTP %s", response.status_code)
        reasons = {400: "rejected the request", 401: "rejected the API key",
                   403: "daily quota or plan limit reached", 429: "rate limit reached"}
        raise NewsError(f"GNews: {reasons.get(response.status_code, 'service error')} "
                        f"(HTTP {response.status_code}).")
    try:
        items = response.json()["articles"]
        label = "Search" if query else category
        records = [normalize(
            a.get("title"), a.get("url"), (a.get("source") or {}).get("name"), a.get("description"),
            a.get("publishedAt"), a.get("image"), a.get("content"), label, country, "GNews")
            for a in items]
    except (ValueError, KeyError, TypeError, AttributeError):
        raise NewsError("GNews returned an unreadable response.") from None
    return [r for r in records if r]
