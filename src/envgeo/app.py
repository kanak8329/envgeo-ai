"""Streamlit chat page (Stage 3: plain chat, no tools)."""
import streamlit as st

from envgeo.config import get_settings
from envgeo.llm import LLMClient
from envgeo.logging_setup import setup_logging
from envgeo.prompts import build_messages

st.set_page_config(page_title="EnvGeo AI", page_icon="🌏")


@st.cache_resource
def get_llm():
    setup_logging(get_settings().log_level)
    return LLMClient()


st.title("EnvGeo AI")
st.caption(f"Model: {get_settings().llm_model} | plain chat, no data or tools connected yet")

if "history" not in st.session_state:
    st.session_state.history = []

for m in st.session_state.history:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

if prompt := st.chat_input("Ask a question"):
    st.session_state.history.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        try:
            with st.spinner("Thinking..."):
                reply = get_llm().chat(build_messages(st.session_state.history)).content
            st.markdown(reply)
            st.session_state.history.append({"role": "assistant", "content": reply})
        except Exception as e:
            st.error(f"LLM call failed: {e}. Is Ollama running?")