"""Charts built only from the collected dataset."""
import pandas as pd
import streamlit as st


def topic_chart(topics):
    frame = pd.DataFrame({"Topic": [t["topic"] for t in topics],
                          "Articles": [t["count"] for t in topics]})
    st.bar_chart(frame, x="Topic", y="Articles", color="#22D3EE", horizontal=True)
