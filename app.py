"""WorldPulse AI 2.0 - Streamlit entry point. Run with: streamlit run app.py"""
import logging
import re
import uuid
from datetime import datetime, timezone

import streamlit as st

from agents import ranking_agent
from agents.coordinator import Coordinator
from agents.summarization_agent import article_text
from agents.verification_agent import WARNING
from components.charts import topic_chart
from components.metrics import metric_row
from components.news_cards import esc, render_cards
from components.sidebar import go_to, render_sidebar
from config import APP_NAME, NEWS_CACHE_SECONDS, TAGLINE, db_path, get_setting
from database.db_manager import Database
from services.gemini_service import GeminiService
from utils.helpers import format_date

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")

st.set_page_config(page_title=APP_NAME, page_icon="🌍", layout="wide")

CSS = """<style>
.stApp{background:#080F1E;color:#F1F5F9}
[data-testid="stSidebar"]{background:#0D1729}
[data-testid="stVerticalBlockBorderWrapper"]{border-radius:14px}
div[class*="st-key-"] button,.stButton button,.stLinkButton a{border-radius:9px}
.wp-hero{padding:20px 24px;border-radius:16px;border:1px solid #1e3352;
  background:linear-gradient(120deg,#121F33,#0f2a44);margin-bottom:6px}
.wp-hero h1{margin:0;font-size:1.7rem;color:#F1F5F9}.wp-hero p{margin:6px 0 0;color:#94A3B8}
.wp-metrics{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}
.wp-metric{background:#121F33;border:1px solid #1e3352;border-radius:12px;padding:12px 16px}
.wp-metric span{display:block;color:#94A3B8;font-size:.78rem}.wp-metric b{font-size:1.15rem;color:#22D3EE}
.wp-card{overflow-wrap:anywhere}
.wp-img,.wp-noimg{width:100%;height:170px;border-radius:10px;object-fit:cover;margin-bottom:10px}
.wp-noimg{display:flex;align-items:center;justify-content:center;background:#0D1729;color:#64748B;font-size:.8rem}
.wp-title{font-weight:650;font-size:1.05rem;line-height:1.35;margin:8px 0 4px;color:#F1F5F9}
.wp-meta{color:#94A3B8;font-size:.78rem;margin-bottom:6px}.wp-desc{color:#cbd5e1;font-size:.88rem;min-height:3.8em}
.wp-badge{display:inline-block;border:1px solid #27466e;border-radius:99px;padding:1px 9px;margin-right:6px;
  font-size:.72rem;color:#93c5fd}.wp-badge.ai{color:#22D3EE;border-color:#155e75}
.wp-status{display:inline-block;border-radius:8px;padding:3px 12px;font-weight:700;font-size:.82rem;color:#080F1E}
</style>"""
STATUS_COLOURS = {"Supported": "#22C55E", "Disputed": "#EF4444",
                  "Insufficient Evidence": "#F59E0B", "Unverified": "#94A3B8"}


@st.cache_resource
def get_database():
    try:
        return Database(db_path())
    except Exception as exc:  # e.g. read-only disk: fall back to a temporary file
        logging.error("Database unavailable: %s", type(exc).__name__)
        import os
        import tempfile
        return Database(os.path.join(tempfile.gettempdir(), "worldpulse_fallback.db"))


@st.cache_data(ttl=NEWS_CACHE_SECONDS, show_spinner="Collecting news…")
def load_news(category, country, query):
    return Coordinator(GeminiService(), get_database()).collect(category, country, query)


def get_owner():
    """Anonymous id kept in the page address, so saves survive a reload of a bookmarked link."""
    owner = st.query_params.get("u", "")
    if not re.fullmatch(r"[0-9a-f]{32}", owner):
        owner = st.session_state.setdefault("owner", uuid.uuid4().hex)
        st.query_params["u"] = owner
    return owner


def md(text):
    """Show untrusted or AI text literally (no Markdown, links or HTML)."""
    return re.sub(r"([\\`*_{}\[\]()#+\-.!|<>~$:])", r"\\\1", str(text))


def link_list(items):
    for item in items:
        st.link_button(f"{item['publisher']}: {item['title'][:80]} ↗", item["url"])


def pick_article(articles, state_prefix, label):
    """Selectbox with its own state per page. Returns the chosen article."""
    chosen = st.session_state.get(f"{state_prefix}_article")
    pool = {a["id"]: a for a in articles}
    wanted = st.session_state.get(f"{state_prefix}_id")
    if chosen and wanted == chosen["id"]:
        pool.setdefault(chosen["id"], chosen)  # keep a saved or filtered-out article selectable
    if not pool:
        st.info("No articles to analyse yet. Try another category or press Refresh.")
        return None
    ids = list(pool)
    key = f"{state_prefix}_select"
    if st.session_state.get(key) not in ids:
        st.session_state[key] = wanted if wanted in pool else ids[0]
    selected = st.selectbox(label, ids, key=key,
                            format_func=lambda i: f"{pool[i]['title']}  —  {pool[i]['publisher']}")
    st.session_state[f"{state_prefix}_id"] = selected
    st.session_state[f"{state_prefix}_article"] = pool[selected]
    return pool[selected]


def article_header(article):
    st.subheader(md(article["title"]))
    st.caption(md(f"{article['publisher']} · {format_date(article.get('published'))} · {article.get('category')}"))
    st.link_button("Read original reporting ↗", article["url"])


def show_summary(result):
    if result["status"] == "ai":
        st.markdown(f"**✨ AI-generated summary** · `{result.get('model', '')}`")
        st.markdown(md(result["summary"]))
        st.markdown(f"**Main event:** {md(result['main_event'])}")
        st.markdown("**Three key takeaways**")
        for point in result["takeaways"]:
            st.markdown(f"- {md(point)}")
        if result["plain_language"]:
            st.markdown(f"**In simple words:** {md(result['plain_language'])}")
        if result["entities"]:
            st.markdown("**Important entities:** " + md(", ".join(result["entities"])))
        st.markdown("**Information limitations**")
        for item in result["limitations"]:
            st.caption("• " + md(item))
    else:
        st.warning(result["error"])
        st.markdown("**Publisher Description** (not AI-generated)")
        st.markdown(md(result["publisher_description"]))


def page_overview(data, coordinator, owner, saved_urls, category, country_name):
    now = datetime.now(timezone.utc)
    articles = data["articles"]
    st.html(f'<div class="wp-hero"><h1>Welcome to WorldPulse AI 🌍</h1>'
            f'<p>{esc(TAGLINE)} · {esc(now.strftime("%A, %d %B %Y · %H:%M UTC"))}</p></div>')
    metric_row([("Collected articles", len(articles)),
                ("News sources", len({a["publisher"] for a in articles})),
                ("Category", category), ("Country", country_name),
                ("Last update", format_date(data["fetched_at"]))])
    left, right = st.columns([2, 1])
    with left:
        st.subheader("Top headlines")
        render_cards(ranking_agent.top_stories(articles, 4), coordinator, owner, saved_urls, "ov")
    with right:
        st.subheader("Trending in this collection")
        topics = ranking_agent.trending_topics(articles, 6)
        for topic in topics:
            st.markdown(f"**{md(topic['topic'])}** · {topic['count']} articles")
        if not topics:
            st.caption("No repeated topics yet.")
        st.subheader("Latest AI briefing")
        ready = next(((a, r) for a in articles if (r := coordinator.cached("summary", a))), None)
        with st.container(border=True):
            if ready:
                st.markdown(f"**{md(ready[0]['title'])}**")
                st.markdown(md(ready[1]["summary"]))
            else:
                st.caption("No briefing generated yet. Press Analyze on any story.")
        st.subheader("Fact Check")
        st.button("🔎 Check claims in a story", on_click=go_to, args=("Fact Check",), width="stretch")


def page_latest(category, country, coordinator, owner, saved_urls, base):
    st.header("Latest News")
    a, b = st.columns([3, 1])
    query = a.text_input("Search headlines and descriptions", key="query", max_chars=80).strip()
    order = b.selectbox("Sort by", ["Relevance", "Newest first"])
    data = load_news(category, country, query) if query else base
    articles = data["articles"]
    if query:
        show_errors(data)
        st.caption("Search covers the selected category's RSS feeds; with a GNews key it also searches GNews.")
    publishers = st.multiselect("Publisher", sorted({x["publisher"] for x in articles}))
    if publishers:
        articles = [x for x in articles if x["publisher"] in publishers]
    if order == "Newest first":
        articles = sorted(articles, key=lambda x: x.get("published") or "", reverse=True)
    st.caption(f"{len(articles)} articles")
    with st.expander("How ranking works"):
        st.write(ranking_agent.METHOD)
    if not articles:
        st.info("No matching articles. Try different words, another category or International.")
    render_cards(articles[:30], coordinator, owner, saved_urls, "ln")


def page_briefing(data, coordinator):
    st.header("AI Briefing")
    article = pick_article(data["articles"], "brief", "Select a news article")
    if not article:
        return
    article_header(article)
    if not article_text(article):
        st.info("Only a headline was supplied, so any analysis will be very limited.")
    result = coordinator.cached("summary", article)
    if not result:
        result = st.session_state.get("brief_results", {}).get(article["id"])
        label = "Retry AI analysis" if result else "✨ Analyze with AI"
        if st.button(label, type="primary"):
            with st.spinner("Summarisation agent is reading the article text…"):
                result = coordinator.briefing(article)
            st.session_state.setdefault("brief_results", {})[article["id"]] = result
            st.rerun()
    if result:
        show_summary(result)


def page_factcheck(data, coordinator):
    st.header("Fact Check")
    st.warning(WARNING)
    st.caption("Supported = two or more other publishers match · Disputed = a contradiction was found · "
               "Insufficient Evidence = related coverage but not enough · Unverified = no independent coverage.")
    article = pick_article(data["articles"], "fact", "Select an article")
    if not article:
        return
    article_header(article)
    result = coordinator.cached("factcheck", article)
    if not result:
        result = st.session_state.get("fact_results", {}).get(article["id"])
        if st.button("Retry fact check" if result else "🔎 Extract and check claims", type="primary"):
            with st.spinner("Verification agent is gathering evidence…"):
                result = coordinator.fact_check(article, data["articles"])
            st.session_state.setdefault("fact_results", {})[article["id"]] = result
            st.rerun()
    if not result:
        return
    if result["status"] != "ai":
        st.error(result["error"] + " No assessment was made.")
        if result["related"]:
            st.markdown("**Possibly related coverage (not assessed)**")
            link_list(result["related"])
        return
    if not result["claims"]:
        st.info("No checkable factual claim was found in the supplied text.")
    for number, claim in enumerate(result["claims"], 1):
        with st.container(border=True):
            st.html(f'<span class="wp-status" style="background:{STATUS_COLOURS[claim["status"]]}">'
                    f'{esc(claim["status"])}</span>')
            st.markdown(f"**Claim {number}:** {md(claim['claim'])}")
            st.caption("Why: " + md(claim["reason"]))
            for title, key in (("Supporting evidence", "supporting"), ("Contradicting evidence", "contradicting")):
                st.markdown(f"**{title}**")
                if not claim[key]:
                    st.caption("None found.")
                for item in claim[key]:
                    st.markdown(f"> {md(item['quote'])}")
                    link_list([item])
    if result["not_checkable"]:
        st.markdown("**Opinions and predictions (not fact-checked)**")
        for item in result["not_checkable"]:
            st.markdown(f"- *{item['type'].title()}:* {md(item['claim'])}")
    if result["related"]:
        with st.expander(f"Related coverage examined ({len(result['related'])})"):
            link_list(result["related"])
    for item in result["limitations"]:
        st.caption("• " + md(item))


def page_trending(data):
    st.header("Trending Topics")
    st.info("These are topics repeated within the articles collected for your current filters. "
            "They are not worldwide or social-media trends.")
    topics = ranking_agent.trending_topics(data["articles"])
    if not topics:
        st.caption("No topic appears in more than one headline yet.")
        return
    topic_chart(topics)
    for topic in topics:
        with st.expander(f"{topic['topic']} — {topic['count']} related articles"):
            st.caption("Most recent: " + format_date(topic["latest"]))
            for item in topic["articles"]:
                st.markdown(md(f"{item['title']} — {item['publisher']}, {format_date(item.get('published'))}"))
                st.link_button("Read original ↗", item["url"])


def page_saved(coordinator, owner, saved, saved_urls):
    st.header("Saved Articles")
    st.caption("Saved to this app's database under the anonymous id in your page address. Bookmark this page "
               "to return. Free hosting can erase the database when the app restarts.")
    if not saved:
        st.info("Nothing saved yet. Use the Save button on any news card.")
        return
    for article in saved:
        with st.container(border=True):
            render_cards([article], coordinator, owner, saved_urls, "sd", columns=1)
            st.caption("Saved " + datetime.fromtimestamp(article["saved_at"], timezone.utc)
                       .strftime("%d %b %Y, %H:%M UTC"))
            summary = coordinator.db.latest_analysis(article["url"], "summary")
            if summary:
                with st.expander("Saved AI summary"):
                    show_summary(summary)


def page_about():
    st.header("About Project")
    st.markdown(f"**{APP_NAME}** — {TAGLINE}  \nBuilt for the Pak Angels Generative & Agentic AI "
                "Hackathon, Cohort 12.")
    st.markdown("""
| Agent | Job |
|---|---|
| Research | Collects GNews and RSS items, normalises, removes duplicates, groups stories |
| Summarization | Gemini summary with three takeaways, or the publisher description |
| Verification | Extracts claims and compares them with other publishers |
| Ranking | Transparent heuristic ordering and topic detection |
| Coordinator | Runs the workflow, handles failures, caches results |
""")
    st.caption(ranking_agent.METHOD)
    st.caption("Article text is limited to what providers supply. " + WARNING)


def show_errors(data):
    for note in data["notes"]:
        st.caption("ℹ️ " + note)
    if data["errors"]:
        with st.expander(f"⚠️ {len(data['errors'])} news source(s) had problems"):
            for error in data["errors"]:
                st.write(error)


def main():
    st.html(CSS)
    st.session_state.setdefault("page", "Overview")
    gemini = GeminiService()
    database = get_database()
    coordinator = Coordinator(gemini, database)
    owner = get_owner()
    category, country = render_sidebar(gemini, bool(get_setting("GNEWS_API_KEY")), load_news.clear)
    page = st.session_state["page"]
    try:
        saved = database.saved_articles(owner)
    except Exception as exc:
        logging.error("Saved articles unavailable: %s", type(exc).__name__)
        saved = []
    saved_urls = {a["url"] for a in saved}
    if "flash" in st.session_state:
        st.warning(st.session_state.pop("flash"))

    if page == "Saved Articles":
        page_saved(coordinator, owner, saved, saved_urls)
        return
    if page == "About Project":
        page_about()
        return
    data = load_news(category, country, "")
    show_errors(data)
    if not data["articles"]:
        st.warning("No news could be collected. Check your connection or keys, then press Refresh.")
    if page == "Overview":
        page_overview(data, coordinator, owner, saved_urls, category, st.session_state["country"])
    elif page == "Latest News":
        page_latest(category, country, coordinator, owner, saved_urls, data)
    elif page == "AI Briefing":
        page_briefing(data, coordinator)
    elif page == "Fact Check":
        page_factcheck(data, coordinator)
    else:
        page_trending(data)


main()
