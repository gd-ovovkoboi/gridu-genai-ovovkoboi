import streamlit as st
import pandas as pd

def render_chat_message(msg: dict):
    """Renders a single chat message in the Streamlit UI."""
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("sql"):
            st.code(msg["sql"], language="sql")
        if "df" in msg and isinstance(msg.get("df"), pd.DataFrame):
            st.dataframe(msg["df"])
        if "chart" in msg:
            st.image(msg["chart"])
