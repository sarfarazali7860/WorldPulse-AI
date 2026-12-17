"""All settings in one place. Secrets come from Streamlit Secrets, env vars or a local .env."""
import os

from dotenv import load_dotenv

load_dotenv()

APP_NAME = "WorldPulse AI 2.0"
TAGLINE = "Understand the World. Intelligently."
DEFAULT_MODEL = "gemini-3.8-flash"  # change with the GEMINI_MODEL setting

NEWS_CACHE_SECONDS = 600
SUMMARY_CACHE_SECONDS = 24 * 3600
FACTCHECK_CACHE_SECONDS = 6 * 3600
HTTP_TIMEOUT = 10

PLACEHOLDERS = ("", "YOUR_GEMINI_API_KEY", "YOUR_GNEWS_API_KEY", "YOUR_SUPPORTED_MODEL")


def get_setting(name, default=""):
    """Read a setting: Streamlit Secrets first, then environment variables."""
    value = None
    try:
        import streamlit as st
        value = st.secrets.get(name)
    except Exception:  # no secrets.toml file: that is normal for local use
        value = None
    value = str(value or os.getenv(name) or "").strip()
    return default if value in PLACEHOLDERS else value


def db_path():
    return get_setting("WORLDPULSE_DB", "worldpulse.db")


CATEGORIES = ["World", "Politics", "Business", "Technology", "Science",
              "Health", "Sports", "Entertainment", "Environment"]

# GNews has no "politics" or "environment" category, so those use keyword search.
GNEWS_CATEGORY = {"World": "world", "Business": "business", "Technology": "technology",
                  "Science": "science", "Health": "health", "Sports": "sports",
                  "Entertainment": "entertainment"}
GNEWS_QUERY = {"Politics": "politics OR election OR parliament OR government",
               "Environment": "environment OR climate OR wildlife OR pollution"}

COUNTRIES = {"International": "", "Pakistan": "pk", "United States": "us", "United Kingdom": "gb",
             "India": "in", "Canada": "ca", "Australia": "au", "Germany": "de", "France": "fr",
             "Japan": "jp", "China": "cn", "Brazil": "br"}

_BBC = "https://feeds.bbci.co.uk/news/{}rss.xml"
_GUARDIAN = "https://www.theguardian.com/{}/rss"

# International RSS feeds: category -> [(publisher, url)]
RSS_FEEDS = {
    "World": [("BBC News", _BBC.format("world/")), ("The Guardian", _GUARDIAN.format("world")),
              ("Al Jazeera", "https://www.aljazeera.com/xml/rss/all.xml"),
              ("NPR", "https://feeds.npr.org/1004/rss.xml")],
    "Politics": [("BBC News", _BBC.format("politics/")), ("The Guardian", _GUARDIAN.format("politics")),
                 ("NPR", "https://feeds.npr.org/1014/rss.xml")],
    "Business": [("BBC News", _BBC.format("business/")), ("The Guardian", _GUARDIAN.format("business")),
                 ("NPR", "https://feeds.npr.org/1006/rss.xml")],
    "Technology": [("BBC News", _BBC.format("technology/")), ("The Guardian", _GUARDIAN.format("technology")),
                   ("NPR", "https://feeds.npr.org/1019/rss.xml")],
    "Science": [("BBC News", _BBC.format("science_and_environment/")),
                ("The Guardian", _GUARDIAN.format("science")), ("NPR", "https://feeds.npr.org/1007/rss.xml")],
    "Health": [("BBC News", _BBC.format("health/")), ("The Guardian", _GUARDIAN.format("society/health")),
               ("NPR", "https://feeds.npr.org/1128/rss.xml")],
    "Sports": [("BBC Sport", "https://feeds.bbci.co.uk/sport/rss.xml"),
               ("The Guardian", _GUARDIAN.format("sport"))],
    "Entertainment": [("BBC News", _BBC.format("entertainment_and_arts/")),
                      ("The Guardian", _GUARDIAN.format("culture"))],
    "Environment": [("The Guardian", _GUARDIAN.format("environment")),
                    ("BBC News", _BBC.format("science_and_environment/"))],
}

_DAWN = "https://www.dawn.com/feeds/{}"
_HINDU = "https://www.thehindu.com/{}/feeder/default.rss"
_CBC = "https://www.cbc.ca/webfeed/rss/rss-{}"

# National feeds. Other countries and categories rely on GNews.
COUNTRY_FEEDS = {
    "pk": {"World": [("Dawn", _DAWN.format("home"))], "Politics": [("Dawn", _DAWN.format("pakistan"))],
           "Business": [("Dawn", _DAWN.format("business"))], "Technology": [("Dawn", _DAWN.format("tech"))],
           "Sports": [("Dawn", _DAWN.format("sport"))]},
    "gb": {"World": [("BBC News", _BBC.format("uk/"))], "Politics": [("BBC News", _BBC.format("politics/"))]},
    "us": {"World": [("NPR", "https://feeds.npr.org/1003/rss.xml")],
           "Politics": [("NPR", "https://feeds.npr.org/1014/rss.xml")]},
    "in": {"World": [("The Hindu", _HINDU.format("news/national"))],
           "Business": [("The Hindu", _HINDU.format("business"))],
           "Sports": [("The Hindu", _HINDU.format("sport"))]},
    "ca": {"World": [("CBC News", _CBC.format("canada"))], "Politics": [("CBC News", _CBC.format("politics"))],
           "Business": [("CBC News", _CBC.format("business"))]},
}
