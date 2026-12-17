"""Metric cards."""
import streamlit as st

from components.news_cards import esc


def metric_row(items):
    """items: list of (label, value). The CSS grid wraps on small screens."""
    cells = "".join(f'<div class="wp-metric"><span>{esc(k)}</span><b>{esc(v)}</b></div>' for k, v in items)
    st.html(f'<div class="wp-metrics">{cells}</div>')
