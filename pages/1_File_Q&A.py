import os

from dotenv import load_dotenv
import streamlit as st
from openai import OpenAI

load_dotenv()

GROQ_BASE_URL = "https://api.groq.com/openai/v1"
GROQ_MODEL = "openai/gpt-oss-120b"
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()

with st.sidebar:
    "[View the source code](https://github.com/streamlit/llm-examples/blob/main/pages/1_File_Q%26A.py)"
    "[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/streamlit/llm-examples?quickstart=1)"

st.title("📝 File Q&A with Groq")
if not GROQ_API_KEY:
    st.info("Set GROQ_API_KEY in .env to continue.")

uploaded_file = st.file_uploader("Upload an article", type=("txt", "md"))
question = st.text_input(
    "Ask something about the article",
    placeholder="Can you give me a short summary?",
    disabled=not uploaded_file,
)

if uploaded_file and question and GROQ_API_KEY:
    article = uploaded_file.read().decode()
    client = OpenAI(api_key=GROQ_API_KEY, base_url=GROQ_BASE_URL)
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "user",
                "content": (
                    f"Here's an article:\n\n<article>\n{article}\n\n</article>\n\n{question}"
                ),
            }
        ],
        max_tokens=512,
        extra_body={"reasoning_effort": "low"},
    )
    st.write("### Answer")
    st.write(response.choices[0].message.content or "")
