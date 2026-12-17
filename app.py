
from dotenv import load_dotenv
load_dotenv()

import streamlit as st
from news_api import fetch_news
from agents import run_pipeline
from datetime import datetime

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="WorldPulse AI | Global Intelligence",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# PREMIUM DARK THEME
# --------------------------------------------------

st.markdown("""
<style>

/* Main application */
.stApp {
    background: #080F1D;
    color: #E5EDF8;
    font-family: 'Inter', sans-serif;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #0D1728;
    border-right: 1px solid #1E3049;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #B8C7DA;
}

/* Typography */
h1, h2, h3 {
    color: #F1F6FF !important;
    font-weight: 700 !important;
}

p, label {
    color: #C1CEE0;
}

.small-muted {
    color: #8295AF;
    font-size: 13px;
}

/* Hero */
.hero {
    background: linear-gradient(120deg, #122849, #102039 55%, #102B42);
    border: 1px solid #24496A;
    border-radius: 20px;
    padding: 30px;
    margin-bottom: 25px;
}

.hero-label {
    color: #55D6F5;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.hero-title {
    color: #FFFFFF;
    font-size: 36px;
    font-weight: 800;
    margin: 12px 0;
}

.hero-description {
    color: #B6C8DD;
    font-size: 15px;
}

/* Metrics */
[data-testid="stMetric"] {
    background: #111E32;
    border: 1px solid #263B56;
    border-radius: 15px;
    padding: 19px;
}

[data-testid="stMetricLabel"] {
    color: #91A6C1 !important;
}

[data-testid="stMetricValue"] {
    color: #5BD6F5 !important;
}

/* News cards */
.news-card {
    background: #111E32;
    border: 1px solid #263B56;
    border-radius: 15px;
    padding: 20px;
    margin-bottom: 15px;
}

.news-card:hover {
    border-color: #3AAED8;
}

.news-title {
    color: #F0F6FF;
    font-size: 18px;
    font-weight: 700;
}

.news-meta {
    color: #8298B4;
    font-size: 12px;
    margin: 8px 0;
}

.news-description {
    color: #B9C8DA;
    font-size: 14px;
    line-height: 1.7;
}

/* Section labels */
.section-label {
    color: #55D6F5;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1.5px;
    margin-bottom: 7px;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(90deg, #147EB5, #16A6CE);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 650;
    padding: 10px 18px;
    min-height: 42px;
}

.stButton > button:hover {
    background: #1AB5DD;
    color: white;
    border: none;
}

/* Inputs */
.stTextInput input, .stSelectbox div[data-baseweb="select"] {
    background: #111E32;
    color: #EAF2FF;
    border-color: #304662;
}

/* Analysis panel */
.analysis-panel {
    background: #111E32;
    border: 1px solid #29445F;
    border-radius: 16px;
    padding: 22px;
    margin: 12px 0;
}

/* Dividers */
hr {
    border-color: #263B56;
}

/* Footer */
.footer {
    border-top: 1px solid #263B56;
    padding-top: 20px;
    margin-top: 40px;
    text-align: center;
    color: #7186A2;
    font-size: 12px;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# REUSABLE FUNCTIONS
# --------------------------------------------------

@st.cache_data(ttl=600, show_spinner=False)
def load_news(cat, ctry):
    return fetch_news(
        category=cat,
        country=ctry,
        max_items=30
    )


def render_news_card(item, number=None):
    title = item.get("title") or "Untitled story"
    source = item.get("source") or "Unknown source"
    published = item.get("published_at") or "Date unavailable"
    description = item.get("description") or "No description available."

    if number is not None:
        st.markdown(
            f'<div class="news-card">'
            f'<div class="section-label">TOP STORY #{number}</div>'
            f'<div class="news-title">{title}</div>'
            f'<div class="news-meta">{source} &nbsp; • &nbsp; {published}</div>'
            f'<div class="news-description">{description}</div>'
            f'</div>',
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            f'<div class="news-card">'
            f'<div class="news-title">{title}</div>'
            f'<div class="news-meta">{source} &nbsp; • &nbsp; {published}</div>'
            f'<div class="news-description">{description}</div>'
            f'</div>',
            unsafe_allow_html=True
        )

    if item.get("url"):
        st.link_button("↗ Read original report", item["url"])


def render_footer():
    st.markdown("""
    <div class="footer">
        WORLD PULSE AI &nbsp; • &nbsp;
        GLOBAL NEWS INTELLIGENCE<br><br>
        Powered by Python, Streamlit and Generative AI
    </div>
    """, unsafe_allow_html=True)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown("# 🌍 WorldPulse")
    st.markdown(
        '<div class="section-label">AI NEWS INTELLIGENCE</div>',
        unsafe_allow_html=True
    )

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Overview",
            "Latest News",
            "AI Briefing",
            "Fact Check",
            "About"
        ],
        label_visibility="visible"
    )

    st.divider()

    st.markdown("### ⚙️ News preferences")

    category = st.selectbox(
        "Category",
        [
            "general",
            "world",
            "business",
            "technology",
            "science",
            "health",
            "sports",
            "entertainment"
        ]
    )

    country = st.selectbox(
        "Country",
        ["us", "gb", "in", "pk", "au", "ca"]
    )

    st.caption(
        "News availability depends on your provider plan and API quota."
    )

    refresh = st.button(
        "↻ Refresh news",
        use_container_width=True
    )

    st.divider()

    st.markdown(
        '<div class="small-muted">YOUR INTELLIGENCE HUB</div>',
        unsafe_allow_html=True
    )

    st.caption("Research • Summarize • Understand")


# --------------------------------------------------
# LOAD NEWS
# --------------------------------------------------

if refresh:
    load_news.clear()

with st.spinner("🌐 Gathering global news..."):
    result = load_news(category, country)

articles = result.get("articles", [])
error = result.get("error")


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown("""
<div class="hero">
    <div class="hero-label">GLOBAL NEWS INTELLIGENCE PLATFORM</div>
    <div class="hero-title">Understand the World.<br>
    One Insight at a Time.</div>
    <div class="hero-description">
        Discover global stories, generate AI-powered briefings,
        and examine claims with evidence-aware analysis.
    </div>
</div>
""", unsafe_allow_html=True)

if error:
    st.warning(error)


# --------------------------------------------------
# OVERVIEW
# --------------------------------------------------

if page == "Overview":

    st.markdown(
        '<div class="section-label">YOUR COMMAND CENTER</div>',
        unsafe_allow_html=True
    )

    st.header("Global Intelligence Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Articles collected", len(articles))
    col2.metric("News category", category.title())
    col3.metric("Selected country", country.upper())
    col4.metric(
        "Last updated",
        datetime.now().strftime("%H:%M")
    )

    st.divider()

    left, right = st.columns([2, 1])

    with left:
        st.subheader("🔥 Top Global Stories")
        st.caption("Latest headlines from your selected news feed.")

        if not articles:
            st.info("No news available. Try refreshing or changing filters.")

        for i, item in enumerate(articles[:6], 1):
            render_news_card(item, i)

    with right:
        st.subheader("🌐 Intelligence Hub")

        st.markdown("""
        <div class="analysis-panel">
            <div class="section-label">AI BRIEFING</div>
            <h3>Understand stories faster</h3>
            <p>Turn news articles into short summaries and key takeaways.</p>
        </div>
        <div class="analysis-panel">
            <div class="section-label">FACT CHECK</div>
            <h3>Examine important claims</h3>
            <p>Identify claims that need further evidence and independent verification.</p>
        </div>
        <div class="analysis-panel">
            <div class="section-label">RESEARCH</div>
            <h3>Explore global events</h3>
            <p>Discover news from different categories and countries.</p>
        </div>
        """, unsafe_allow_html=True)


# --------------------------------------------------
# LATEST NEWS
# --------------------------------------------------

elif page == "Latest News":

    st.markdown(
        '<div class="section-label">GLOBAL NEWS FEED</div>',
        unsafe_allow_html=True
    )

    st.header("Latest News")
    st.caption("Explore and search the latest collected news.")

    query = st.text_input(
        "🔎 Search news",
        placeholder="Search headlines, topics or descriptions..."
    )

    filtered = [
        item for item in articles
        if query.lower() in (
            (item.get("title") or "") + " " +
            (item.get("description") or "")
        ).lower()
    ] if query else articles

    st.markdown(f"**{len(filtered)} stories found**")

    if not filtered:
        st.info("No matching stories found.")

    for item in filtered:
        render_news_card(item)


# --------------------------------------------------
# AI BRIEFING
# --------------------------------------------------

elif page == "AI Briefing":

    st.markdown(
        '<div class="section-label">GENERATIVE AI ANALYSIS</div>',
        unsafe_allow_html=True
    )

    st.header("AI News Briefing")
    st.caption("Transform news articles into clear, concise intelligence.")

    if not articles:
        st.warning("No articles available. Refresh news or change category.")

    else:
        options = [
            f"{i+1}. {(x.get('title') or 'Untitled')[:110]}"
            for i, x in enumerate(articles)
        ]

        idx = st.selectbox(
            "Select a news story",
            range(len(options)),
            format_func=lambda i: options[i],
            key="briefing_article"
        )

        selected = articles[idx]

        st.markdown("### " + (selected.get("title") or "Untitled story"))
        st.caption(
            f"{selected.get('source', 'Unknown')} • "
            f"{selected.get('published_at', '')}"
        )

        st.write(
            selected.get("description") or "No description available."
        )

        if selected.get("url"):
            st.link_button("↗ Read original article", selected["url"])

        if st.button("✨ Generate AI Briefing", type="primary"):
            with st.spinner("AI agents are analyzing the article..."):
                st.session_state["briefing_analysis"] = run_pipeline(selected)

        analysis = st.session_state.get("briefing_analysis")

        if analysis:
            st.divider()

            st.subheader("🧠 AI-Generated Summary")

            st.markdown(
                f'<div class="analysis-panel">'
                f'{analysis.get("summary", "Summary unavailable.")}'
                f'</div>',
                unsafe_allow_html=True
            )

            st.subheader("📌 Key Takeaways")

            for point in analysis.get("takeaways", []):
                st.markdown(f"- {point}")


# --------------------------------------------------
# FACT CHECK
# --------------------------------------------------

elif page == "Fact Check":

    st.markdown(
        '<div class="section-label">EVIDENCE-AWARE ANALYSIS</div>',
        unsafe_allow_html=True
    )

    st.header("AI Fact Check")
    st.caption(
        "Identify claims that require further investigation. "
        "AI assessments are not proof of truth."
    )

    if not articles:
        st.info("No articles available.")

    else:
        options = [
            f"{i+1}. {(x.get('title') or 'Untitled')[:110]}"
            for i, x in enumerate(articles)
        ]

        idx = st.selectbox(
            "Select article to examine",
            range(len(options)),
            format_func=lambda i: options[i],
            key="factcheck_article"
        )

        selected = articles[idx]

        st.markdown("### " + (selected.get("title") or "Untitled story"))
        st.write(selected.get("description") or "No description available.")

        if st.button("🔍 Examine claims", type="primary"):
            with st.spinner("Examining claims and available evidence..."):
                st.session_state["factcheck_analysis"] = run_pipeline(selected)

        analysis = st.session_state.get("factcheck_analysis")

        if analysis:
            st.divider()

            status = analysis.get("status", "Unverified")
            reason = analysis.get("reason", "Further evidence is needed.")

            st.subheader("Assessment")

            st.info(f"**Status: {status}**\n\n{reason}")

            st.subheader("Claims requiring verification")

            claims = analysis.get("claims", [])

            if claims:
                for claim in claims:
                    st.markdown(f"- {claim}")
            else:
                st.caption("No specific claims were extracted.")

            st.warning(
                "This is an AI-assisted assessment of supplied article text. "
                "It does not independently establish whether a claim is true."
            )


# --------------------------------------------------
# ABOUT
# --------------------------------------------------

elif page == "About":

    st.markdown(
        '<div class="section-label">ABOUT THE PLATFORM</div>',
        unsafe_allow_html=True
    )

    st.header("About WorldPulse AI")

    st.markdown("""
    WorldPulse AI is a Generative AI and Agentic AI news intelligence
    platform designed to make global information easier to understand.

    It collects news, generates concise summaries, extracts important
    claims and highlights where additional evidence is required.
    """)

    st.divider()

    st.subheader("⚡ Multi-Agent Workflow")

    workflow = [
        ("01", "Research Agent", "Collects and organizes news articles."),
        ("02", "Summarization Agent", "Generates concise news briefings."),
        ("03", "Verification Agent", "Extracts claims and assesses evidence limitations."),
        ("04", "Ranking Agent", "Prioritizes stories using available information."),
        ("05", "Coordinator", "Coordinates the analysis workflow.")
    ]

    for number, title, description in workflow:
        st.markdown(
            f'<div class="news-card">'
            f'<span class="section-label">{number}</span>'
            f'<div class="news-title">{title}</div>'
            f'<div class="news-description">{description}</div>'
            f'</div>',
            unsafe_allow_html=True
        )

    st.divider()

    st.subheader("Technology Stack")

    st.markdown("""
    - Python
    - Streamlit
    - Google Gemini API
    - GNews API and RSS
    - Agent-based AI workflow
    - GitHub
    """)

    st.warning(
        "WorldPulse AI is a prototype. AI-generated information may be "
        "incomplete or inaccurate. Always consult original sources."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

render_footer()
