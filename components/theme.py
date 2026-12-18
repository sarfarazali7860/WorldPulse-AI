"""The "analytics console" look: navy background, highlighted side menu, glowing panels."""
import streamlit as st

CSS = """<style>
.stApp{background:radial-gradient(1200px 600px at 55% -10%,#122650 0%,#0A1530 45%,#081026 100%);color:#F1F5F9}
[data-testid="stHeader"]{background:transparent}
[data-testid="stMainBlockContainer"]{padding-top:3.2rem}
[data-testid="stSidebar"]{background:#0B1834;border-right:1px solid #16294D}

.wp-hero{padding:20px 24px;border-radius:14px;border:1px solid #1B3358;
  background:linear-gradient(120deg,#10213F,#12325C);margin-bottom:4px}
.wp-hero h1{margin:0;font-size:1.6rem;color:#F1F5F9;padding:0}.wp-hero p{margin:6px 0 0;color:#94A3B8}

/* side menu */
[data-testid="stSidebar"] .stRadio,[data-testid="stSidebar"] .stRadio > div,
[data-testid="stSidebar"] [data-testid="stElementContainer"]:has([role="radiogroup"]){width:100% !important}
[data-testid="stSidebar"] [role="radiogroup"]{gap:4px;width:100%}
[data-testid="stSidebar"] [role="radiogroup"] label{width:100%;margin:0;padding:8px 12px;cursor:pointer;
  border-left:3px solid transparent;border-radius:0 8px 8px 0;color:#94A3B8}
[data-testid="stSidebar"] [role="radiogroup"] label:hover{background:#10234A}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked){background:#122B57;border-left-color:#2A8CFF}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p{color:#4DA3FF;font-weight:600}
[data-testid="stSidebar"] [role="radiogroup"] label > div > div:first-child:not(:has(p)){display:none}

/* panels and news cards */
[class*="st-key-panel"],[class*="st-key-card"]{background:linear-gradient(160deg,#10213F,#0C1A36);
  border:1px solid #1B3358 !important;border-radius:14px !important;box-shadow:0 6px 24px rgba(0,0,0,.28)}
[class*="st-key-panel"]:hover,[class*="st-key-card"]:hover{border-color:#2A6FB8 !important;
  box-shadow:0 0 22px rgba(42,140,255,.18)}
.stButton button,.stLinkButton a{border-radius:9px;background:#10213F;border:1px solid #24426F}
.stButton button:hover,.stLinkButton a:hover{border-color:#2A8CFF;color:#4DA3FF}
.stButton button[kind="primary"]{background:#1F6FE0;border-color:#2A8CFF;color:#fff}

.wp-console{display:flex;align-items:center;gap:10px;padding:12px 16px;margin-bottom:4px;
  border:1px solid #1B3358;border-radius:12px;background:#0E1D3A;font-weight:700;letter-spacing:.06em;font-size:.95rem}
.wp-console i{font-style:normal;color:#22D3EE}.wp-console small{margin-left:auto;color:#94A3B8;
  font-weight:400;letter-spacing:0}
.wp-metrics{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}
.wp-metric{background:linear-gradient(160deg,#10213F,#0C1A36);border:1px solid #1B3358;border-radius:12px;
  padding:12px 16px}.wp-metric span{display:block;color:#94A3B8;font-size:.76rem}
.wp-metric b{font-size:1.15rem;color:#4DA3FF}
.wp-panel-title{font-weight:650;font-size:.95rem;color:#F1F5F9}.wp-panel-sub{color:#7C8DB0;font-size:.72rem}
.wp-bar{display:grid;grid-template-columns:minmax(70px,34%) 1fr 34px;gap:8px;align-items:center;
  font-size:.78rem;color:#CBD5E1;margin:9px 0}
.wp-bar span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.wp-bar div{height:5px;border-radius:9px;background:#172A4D;overflow:hidden}
.wp-bar div i{display:block;height:100%;border-radius:9px;background:linear-gradient(90deg,#179C9C,#2A8CFF)}
.wp-bar b{font-weight:500;color:#4DA3FF;text-align:right}
.wp-card{overflow-wrap:anywhere}
.wp-img,.wp-noimg{width:100%;height:170px;border-radius:10px;object-fit:cover;margin-bottom:10px}
.wp-noimg{display:flex;align-items:center;justify-content:center;background:#0A1630;color:#64748B;font-size:.8rem}
.wp-title{font-weight:650;font-size:1.05rem;line-height:1.35;margin:8px 0 4px;color:#F1F5F9}
.wp-meta{color:#94A3B8;font-size:.78rem;margin-bottom:6px}.wp-desc{color:#cbd5e1;font-size:.88rem;min-height:3.8em}
.wp-badge{display:inline-block;border:1px solid #27466e;border-radius:99px;padding:1px 9px;margin-right:6px;
  font-size:.72rem;color:#93c5fd}.wp-badge.ai{color:#22D3EE;border-color:#155e75}
.wp-status{display:inline-block;border-radius:8px;padding:3px 12px;font-weight:700;font-size:.82rem;color:#080F1E}
</style>"""


def apply_theme():
    st.html(CSS)


def console_header(section):
    st.html('<div class="wp-console"><i>∿</i> WORLDPULSE AI · ANALYTICS CONSOLE'
            f'<small>{section}</small></div>')
