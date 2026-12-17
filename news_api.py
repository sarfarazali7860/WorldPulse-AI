import os, requests, xml.etree.ElementTree as ET
from urllib.parse import quote

GNEWS_URL = "https://gnews.io/api/v4/top-headlines"

def _normalize_gnews(item):
    source = item.get("source") or {}
    return {
        "title": item.get("title", ""),
        "description": item.get("description", ""),
        "content": item.get("content", ""),
        "url": item.get("url", ""),
        "image": item.get("image", ""),
        "published_at": item.get("publishedAt", ""),
        "source": source.get("name", "Unknown source"),
    }

def _rss_fallback(max_items=20):
    feeds = [
        ("BBC World", "https://feeds.bbci.co.uk/news/world/rss.xml"),
        ("NPR", "https://feeds.npr.org/1004/rss.xml"),
    ]
    out = []
    for source, url in feeds:
        try:
            response = requests.get(url, timeout=12, headers={"User-Agent":"WorldPulseAI/1.0"})
            response.raise_for_status()
            root = ET.fromstring(response.content)
            for item in root.findall(".//item"):
                out.append({
                    "title": item.findtext("title", default=""),
                    "description": item.findtext("description", default=""),
                    "content": item.findtext("description", default=""),
                    "url": item.findtext("link", default=""),
                    "image": "",
                    "published_at": item.findtext("pubDate", default=""),
                    "source": source,
                })
        except Exception:
            continue
    return out[:max_items]

def fetch_news(category="general", country="us", max_items=30):
    key = os.getenv("GNEWS_API_KEY", "")
    if not key:
        try:
            import streamlit as st
            key = st.secrets.get("GNEWS_API_KEY", "")
        except Exception:
            pass
    if key:
        try:
            params = {"category": category, "lang":"en", "country":country, "max":min(max_items,100), "apikey":key}
            response = requests.get(GNEWS_URL, params=params, timeout=15)
            response.raise_for_status()
            data = response.json()
            return {"articles":[_normalize_gnews(x) for x in data.get("articles",[])], "error":None, "provider":"GNews"}
        except requests.RequestException as exc:
            api_error = f"GNews request failed: {exc}"
        except (ValueError, KeyError):
            api_error = "GNews returned an unexpected response."
    else:
        api_error = "GNEWS_API_KEY is not configured. Showing clearly identified RSS fallback headlines."
    rss = _rss_fallback(max_items)
    return {"articles":rss, "error":api_error if rss else api_error + " RSS fallback is also unavailable.", "provider":"RSS fallback"}
