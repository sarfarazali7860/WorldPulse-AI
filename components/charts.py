"""Dashboard charts. Every number is counted from the collected articles; nothing is estimated."""
import html
from collections import Counter

import altair as alt
import pandas as pd
import streamlit as st

from utils.helpers import parse_date

BLUE, TEAL = "#2A8CFF", "#179C9C"
PALETTE = [BLUE, TEAL, "#146C94", "#0E7C7B", "#5AB0FF", "#3B5B8C"]


def panel_title(title, subtitle):
    st.html(f'<div class="wp-panel-title">{html.escape(title)}</div>'
            f'<div class="wp-panel-sub">{html.escape(subtitle)}</div>')


def _show(chart, height):
    styled = (chart.properties(height=height, background="transparent")
              .configure_view(strokeWidth=0)
              .configure_axis(labelColor="#8EA0C4", gridColor="#1A2F54", domain=False, ticks=False,
                              title=None, labelFontSize=11)
              .configure_legend(labelColor="#B6C4E0", title=None, orient="bottom", columns=2, labelLimit=120))
    st.altair_chart(styled, width="stretch", theme=None)


def coverage_chart(articles):
    """How many stories were covered by one, two, or three or more publishers."""
    stories = {a.get("story_id", a["id"]): a.get("coverage", 1) for a in articles}
    counts = Counter(min(value, 3) for value in stories.values())
    labels = ["1 source", "2 sources", "3+ sources"]
    frame = pd.DataFrame({"Coverage": labels, "Stories": [counts.get(i, 0) for i in (1, 2, 3)]})
    _show(alt.Chart(frame).mark_bar(size=24, cornerRadiusTopLeft=3, cornerRadiusTopRight=3).encode(
        x=alt.X("Coverage:N", sort=labels, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("Stories:Q", axis=alt.Axis(tickMinStep=1)),
        color=alt.Color("Coverage:N", scale=alt.Scale(domain=labels, range=PALETTE[:3]), legend=None),
        tooltip=["Coverage", "Stories"]), 180)


def publisher_counts(articles, top=5):
    ordered = Counter(a["publisher"] for a in articles).most_common()
    rows = ordered[:top]
    if ordered[top:]:
        rows.append(("Other", sum(count for _, count in ordered[top:])))
    return rows


def source_donut(articles):
    frame = pd.DataFrame(publisher_counts(articles), columns=["Publisher", "Articles"])
    _show(alt.Chart(frame).mark_arc(innerRadius=42, outerRadius=78, stroke="#0E1D3A").encode(
        theta="Articles:Q",
        color=alt.Color("Publisher:N", sort=None, scale=alt.Scale(range=PALETTE)),
        tooltip=["Publisher", "Articles"]), 250)


def timeline_frame(articles, hours=3, points=16):
    """Articles per time block. Undated articles are left out."""
    dates = [d for a in articles if (d := parse_date(a.get("published")))]
    if not dates:
        return pd.DataFrame(columns=["Time", "Articles"])
    blocks = pd.Series(pd.to_datetime(dates, utc=True)).dt.floor(f"{hours}h")
    index = pd.date_range(end=blocks.max(), periods=points, freq=f"{hours}h")
    counts = blocks.value_counts().reindex(index, fill_value=0)
    return pd.DataFrame({"Time": counts.index, "Articles": counts.values})


def timeline_chart(articles):
    frame = timeline_frame(articles)
    if frame.empty:
        st.caption("No publication dates were supplied.")
        return
    fill = alt.Gradient(gradient="linear", x1=0, x2=0, y1=0, y2=1,
                        stops=[alt.GradientStop(color="#0C1A36", offset=1),
                               alt.GradientStop(color=BLUE, offset=0)])
    base = alt.Chart(frame).encode(
        x=alt.X("Time:T", axis=alt.Axis(format="%d %b %Hh", tickCount=5, grid=False), scale=alt.Scale(type="utc")),
        y=alt.Y("Articles:Q", axis=alt.Axis(tickMinStep=1)),
        tooltip=[alt.Tooltip("Time:T", format="%d %b %H:%M"), "Articles:Q"])
    _show(base.mark_area(interpolate="monotone", opacity=0.55, fill=fill,
                         line={"color": BLUE, "strokeWidth": 2.5})
          + base.mark_circle(size=40, color="#22D3EE"), 250)


def progress_bars(rows, total):
    """rows: list of (label, count). Bar length is the share of all collected articles."""
    parts = []
    for label, count in rows:
        share = round(100 * count / total) if total else 0
        parts.append(f'<div class="wp-bar"><span title="{html.escape(label)}">{html.escape(label)}</span>'
                     f'<div><i style="width:{share}%"></i></div><b>{share}%</b></div>')
    if parts:
        st.html("".join(parts))
    else:
        st.caption("Not enough data yet.")


def topic_chart(topics):
    frame = pd.DataFrame({"Topic": [t["topic"] for t in topics],
                          "Articles": [t["count"] for t in topics]})
    _show(alt.Chart(frame).mark_bar(size=14, cornerRadiusEnd=4, color=BLUE).encode(
        x=alt.X("Articles:Q", axis=alt.Axis(tickMinStep=1)), y=alt.Y("Topic:N", sort="-x"),
        tooltip=["Topic", "Articles"]), max(180, 30 * len(topics)))
