"""News cards. All publisher text is HTML-escaped before it is displayed."""
import html

import streamlit as st

from components.sidebar import go_to
from utils.helpers import format_date
from utils.validators import is_safe_url


def esc(value):
    return html.escape("" if value is None else str(value), quote=True)


def toggle_save(db, owner, article, saved):
    try:
        if saved:
            db.remove_article(owner, article["url"])
        else:
            db.save_article(owner, article)
    except Exception:
        st.session_state["flash"] = "Saved articles are temporarily unavailable."


def card_html(article, has_summary):
    image = article.get("image")
    picture = (f'<img class="wp-img" src="{esc(image)}" alt="" loading="lazy" referrerpolicy="no-referrer">'
               if image and is_safe_url(image) else '<div class="wp-noimg">No image supplied</div>')
    badge = '<span class="wp-badge ai">✨ AI summary ready</span>' if has_summary else ""
    covered = (f'<span class="wp-badge">{article["coverage"]} publishers</span>'
               if article.get("coverage", 1) > 1 else "")
    description = article.get("description") or "No description supplied by the publisher."
    return (f'<div class="wp-card">{picture}'
            f'<div><span class="wp-badge">{esc(article.get("category"))}</span>{covered}{badge}</div>'
            f'<div class="wp-title">{esc(article["title"])}</div>'
            f'<div class="wp-meta">{esc(article["publisher"])} · {esc(format_date(article.get("published")))}</div>'
            f'<div class="wp-desc">{esc(description[:240])}{"…" if len(description) > 240 else ""}</div></div>')


def render_cards(articles, coordinator, owner, saved_urls, prefix, columns=2):
    for start in range(0, len(articles), columns):
        for column, article in zip(st.columns(columns), articles[start:start + columns]):
            with column, st.container(border=True, key=f"card_{prefix}_{article['id']}"):
                st.html(card_html(article, bool(coordinator.cached("summary", article))))
                key = f"{prefix}_{article['id']}"
                saved = article["url"] in saved_urls
                st.link_button("Read Original Article ↗", article["url"], width="stretch")
                st.button("✨ Analyze with AI", key=f"an_{key}", width="stretch",
                         on_click=go_to, args=("AI Briefing",),
                         kwargs={"brief_id": article["id"], "brief_article": article,
                                 "brief_select": article["id"]})
                st.button("Remove" if saved else "🔖 Save Article", key=f"sv_{key}", width="stretch",
                         on_click=toggle_save, args=(coordinator.db, owner, article, saved))
