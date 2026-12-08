import os

from dotenv import load_dotenv
from openai import OpenAI
import streamlit as st

load_dotenv()

GROQ_BASE_URL = "https://api.groq.com/openai/v1"
GROQ_MODEL = "openai/gpt-oss-120b"
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
MISSING_KEY = "Set GROQ_API_KEY in .env to continue."

with st.sidebar:
    "[View the source code](https://github.com/streamlit/llm-examples/blob/main/Chatbot.py)"
    "[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/streamlit/llm-examples?quickstart=1)"

st.title("💬 Chatbot")
st.caption("🚀 A Streamlit chatbot powered by Groq")
if not GROQ_API_KEY:
    st.info(MISSING_KEY)

if "messages" not in st.session_state:
    st.session_state["messages"] = [
        {"role": "assistant", "content": "How can I help you?"}
    ]

for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

if prompt := st.chat_input():
    if not GROQ_API_KEY:
        st.stop()

    client = OpenAI(api_key=GROQ_API_KEY, base_url=GROQ_BASE_URL)
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=st.session_state.messages,
        extra_body={"reasoning_effort": "low"},
    )
    msg = response.choices[0].message.content or ""
    st.session_state.messages.append({"role": "assistant", "content": msg})
    st.chat_message("assistant").write(msg)
