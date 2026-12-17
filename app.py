from dotenv import load_dotenv
load_dotenv()

import streamlit as st
from news_api import fetch_news
from agents import run_pipeline
from datetime import datetime

st.set_page_config(page_title="WorldPulse AI", page_icon="🌍", layout="wide")
st.markdown("""
<style>
.stApp {background:#0b1220;color:#e8eef8}
[data-testid="stMetric"] {background:#121d30;padding:16px;border:1px solid #263650;border-radius:14px}
.news-card {background:#121d30;border:1px solid #263650;padding:18px;border-radius:14px;margin:10px 0}
.small-muted {color:#9eacc2;font-size:13px}
</style>
""", unsafe_allow_html=True)

st.title("🌍 WorldPulse AI")
st.caption("Global news intelligence • Research • Summarize • Evidence-aware verification")
with st.sidebar:
    st.header("Explore")
    page = st.radio("Navigation", ["Home", "Latest News", "AI Briefing", "Fact Check", "About"])
    st.divider()
    category = st.selectbox("News category", ["general", "world", "business", "technology", "science", "health", "sports", "entertainment"])
    country = st.selectbox("Country", ["us", "gb", "in", "pk", "au", "ca"])
    st.caption("News availability depends on your provider plan and API quota.")
    refresh = st.button("↻ Refresh news", use_container_width=True)

@st.cache_data(ttl=600, show_spinner=False)
def load_news(cat, ctry):
    return fetch_news(category=cat, country=ctry, max_items=30)

if refresh:
    load_news.clear()

with st.spinner("Collecting current headlines..."):
    result = load_news(category, country)
articles = result.get("articles", [])
error = result.get("error")

if page == "Home":
    st.subheader("Your world, in a clearer view")
    if error: st.warning(error)
    a,b,c = st.columns(3)
    a.metric("Articles collected", len(articles))
    b.metric("News category", category.title())
    c.metric("Last updated", datetime.now().strftime("%H:%M"))
    st.subheader("Top stories")
    for i, item in enumerate(articles[:8], 1):
        with st.container(border=True):
            st.markdown(f"**{i}. {item['title']}**")
            st.caption(f"{item.get('source','Unknown source')} • {item.get('published_at','')}")
            st.write(item.get("description") or "No article description supplied.")
            if item.get("url"): st.link_button("Read original article", item["url"])
elif page == "Latest News":
    st.subheader("Latest news")
    q = st.text_input("Search headlines or descriptions")
    filtered = [x for x in articles if q.lower() in (x.get("title","")+" "+x.get("description","")).lower()] if q else articles
    st.caption(f"{len(filtered)} matching articles")
    for item in filtered:
        with st.container(border=True):
            st.markdown(f"### {item['title']}")
            st.caption(f"{item.get('source','')} • {item.get('published_at','')}")
            st.write(item.get("description") or "")
            if item.get("url"): st.link_button("Open source", item["url"])
elif page in ("AI Briefing", "Fact Check"):
    st.subheader("AI-powered article analysis")
    if not articles:
        st.info("No articles available. Check your API key or try another category.")
    else:
        options = [f"{i+1}. {x['title'][:110]}" for i,x in enumerate(articles)]
        idx = st.selectbox("Choose an article", range(len(options)), format_func=lambda i: options[i])
        selected = articles[idx]
        st.markdown(f"### {selected['title']}")
        st.caption(f"{selected.get('source','')} • {selected.get('published_at','')}")
        if selected.get("url"): st.link_button("Open original source", selected["url"])
        if st.button("Analyze with AI agents", type="primary"):
            with st.spinner("Agents are analyzing this story..."):
                analysis = run_pipeline(selected)
            st.session_state["analysis"] = analysis
        analysis = st.session_state.get("analysis")
        if analysis:
            if page == "AI Briefing" or True:
                st.markdown("#### Short summary")
                st.write(analysis.get("summary", "Summary unavailable."))
                st.markdown("#### Key takeaways")
                for point in analysis.get("takeaways", []): st.markdown(f"- {point}")
            st.markdown("#### Evidence-aware fact check")
            status = analysis.get("status", "Unverified")
            st.info(f"Status: **{status}** — {analysis.get('reason','')}")
            st.markdown("**Claims to check**")
            for claim in analysis.get("claims", []): st.markdown(f"- {claim}")
            st.caption("This is an AI-assisted assessment of the supplied article text, not an independent fact-check unless multiple independent sources and evidence are available.")
else:
    st.subheader("About WorldPulse AI")
    st.write("WorldPulse AI is a Generative AI and Agentic AI prototype that collects news, summarizes articles, highlights claims requiring verification, and helps users understand global events quickly.")
    st.markdown("**Agent workflow**")
    st.markdown("1. Research Agent — collects and normalizes news.\\n2. Summarization Agent — creates a concise briefing.\\n3. Verification Agent — extracts claims and assesses evidence limitations.\\n4. Ranking Agent — prioritizes stories using recency and source coverage.\\n5. Coordinator — orchestrates the workflow.")
    st.markdown("**Technology:** Python • Streamlit • Gemini API • GNews/RSS • GitHub")
    st.warning("Verification is not a guarantee of truth. Always consult original reporting and primary evidence.")
