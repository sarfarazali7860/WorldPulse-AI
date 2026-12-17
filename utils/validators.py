"""Validation of external URLs and AI output."""
import ipaddress
import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit


class InvalidAIResponse(ValueError):
    """Raised when the model's answer is empty, not JSON, or missing fields."""


def is_safe_url(url):
    """Only public http(s) URLs without embedded credentials are accepted."""
    if not isinstance(url, str) or len(url) > 2000 or re.search(r"[\s<>\"'`\\]", url):
        return False
    try:
        parts = urlsplit(url)
        host = parts.hostname
    except ValueError:
        return False
    if parts.scheme not in ("http", "https") or not host or parts.username or parts.password:
        return False
    if host == "localhost" or "." not in host and ":" not in host:
        return False
    try:
        return ipaddress.ip_address(host).is_global
    except ValueError:
        return True


def canonical_url(url):
    """Comparison key for duplicate detection (the original URL is still what we show)."""
    parts = urlsplit(url)
    query = [(k, v) for k, v in parse_qsl(parts.query)
             if not k.lower().startswith(("utm_", "at_")) and k.lower() not in ("fbclid", "gclid", "ref")]
    host = (parts.hostname or "").removeprefix("www.")
    return urlunsplit(("https", host, parts.path.rstrip("/"), urlencode(query), ""))


def domain_of(url):
    host = (urlsplit(url).hostname or "").lower()
    for prefix in ("www.", "m.", "amp.", "feeds."):
        host = host.removeprefix(prefix)
    return {"bbc.co.uk": "bbc.com", "bbci.co.uk": "bbc.com"}.get(host, host)


def _text(value):
    return value.strip() if isinstance(value, str) else ""


def _text_list(value):
    return [_text(v) for v in value if _text(v)] if isinstance(value, list) else []


def validate_summary(data):
    if not isinstance(data, dict):
        raise InvalidAIResponse("Summary is not a JSON object.")
    summary, main_event = _text(data.get("summary")), _text(data.get("main_event"))
    takeaways = _text_list(data.get("takeaways"))
    if not summary or not main_event:
        raise InvalidAIResponse("Summary or main event is empty.")
    if len(takeaways) != 3 or len(data.get("takeaways")) != 3:
        raise InvalidAIResponse("Exactly three non-empty takeaways are required.")
    return {"summary": summary, "main_event": main_event, "takeaways": takeaways,
            "plain_language": _text(data.get("plain_language")),
            "entities": _text_list(data.get("entities"))[:12],
            "limitations": _text_list(data.get("limitations"))}


def validate_claims(data, limit=4):
    if not isinstance(data, dict) or not isinstance(data.get("claims"), list):
        raise InvalidAIResponse("Claims list is missing.")
    claims = []
    for item in data["claims"]:
        if not isinstance(item, dict) or not _text(item.get("claim")):
            continue
        kind = _text(item.get("type")).lower()
        claims.append({"claim": _text(item["claim"]),
                       "type": kind if kind in ("factual", "opinion", "prediction") else "opinion"})
    factual = [c for c in claims if c["type"] == "factual"][:limit]
    return factual + [c for c in claims if c["type"] != "factual"][:limit]
