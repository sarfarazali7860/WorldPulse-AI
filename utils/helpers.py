"""Small, dependency-free helper functions."""
import calendar
import hashlib
import html
import re
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

STOPWORDS = set("""a an and are as at be been but by for from has have he her his how i in into is it its
new news not of on or our over says say said she that the their them they this to up was we were what when
where which who why will with you your after before amid about more than could would can may out off now
one two first last year years day week live latest update updates video watch report reports top us
against under during between his had all some just get take make back still being per""".split())


def clean_text(value, limit=2000):
    """Remove HTML tags and extra whitespace from untrusted publisher text."""
    text = re.sub(r"(?is)<(script|style).*?</\1>", " ", str(value or ""))
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", html.unescape(text)).strip()
    return text[:limit]


def parse_date(value):
    """Return an aware UTC datetime, or None. Dates are never guessed."""
    if not value:
        return None
    try:
        if hasattr(value, "tm_year"):  # feedparser struct_time (already UTC)
            return datetime.fromtimestamp(calendar.timegm(value), tz=timezone.utc)
        text = str(value).strip()
        try:
            parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
        except ValueError:
            parsed = parsedate_to_datetime(text)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed.astimezone(timezone.utc)
    except (ValueError, TypeError, OverflowError):
        return None


def format_date(value):
    parsed = parse_date(value)
    return parsed.strftime("%d %b %Y, %H:%M UTC") if parsed else "Date not provided"


def tokens(text):
    words = re.findall(r"[^\W_]+(?:'[^\W_]+)?", str(text or "").lower())
    return {w for w in words if len(w) > 2 and w not in STOPWORDS and not w.isdigit()}


def similarity(a, b):
    """Jaccard similarity of two texts (0 to 1)."""
    x, y = tokens(a), tokens(b)
    return len(x & y) / len(x | y) if x and y else 0.0


def make_id(*parts):
    return hashlib.sha256("|".join(str(p) for p in parts).encode("utf-8")).hexdigest()[:16]
