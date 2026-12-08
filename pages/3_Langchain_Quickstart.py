import os

from dotenv import load_dotenv
import streamlit as st
from langchain.chat_models import ChatOpenAI

load_dotenv()

GROQ_BASE_URL = "https://api.groq.com/openai/v1"
GROQ_MODEL = "openai/gpt-oss-120b"
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()

st.title("🦜🔗 Langchain Quickstart App")

if not GROQ_API_KEY:
    st.info("Set GROQ_API_KEY in .env to continue.")


def generate_response(input_text):
    llm = ChatOpenAI(
        model_name=GROQ_MODEL,
        temperature=0.7,
        openai_api_key=GROQ_API_KEY,
        openai_api_base=GROQ_BASE_URL,
        model_kwargs={"reasoning_effort": "low"},
    )
    st.info(llm.predict(input_text))


with st.form("my_form"):
    text = st.text_area(
        "Enter text:", "What are 3 key advice for learning how to code?"
    )
    submitted = st.form_submit_button("Submit")
    if submitted and GROQ_API_KEY:
        generate_response(text)
