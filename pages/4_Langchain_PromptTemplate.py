import os

from dotenv import load_dotenv
import streamlit as st
from langchain.chat_models import ChatOpenAI
from langchain.prompts import PromptTemplate

load_dotenv()

GROQ_BASE_URL = "https://api.groq.com/openai/v1"
GROQ_MODEL = "openai/gpt-oss-120b"
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()

st.title("🦜🔗 Langchain - Blog Outline Generator App")

if not GROQ_API_KEY:
    st.info("Set GROQ_API_KEY in .env to continue.")


def blog_outline(topic):
    llm = ChatOpenAI(
        model_name=GROQ_MODEL,
        openai_api_key=GROQ_API_KEY,
        openai_api_base=GROQ_BASE_URL,
        model_kwargs={"reasoning_effort": "low"},
    )
    template = "As an experienced data scientist and technical writer, generate an outline for a blog about {topic}."
    prompt = PromptTemplate(input_variables=["topic"], template=template)
    prompt_query = prompt.format(topic=topic)
    return st.info(llm.predict(prompt_query))


with st.form("myform"):
    topic_text = st.text_input("Enter prompt:", "")
    submitted = st.form_submit_button("Submit")
    if submitted and GROQ_API_KEY:
        blog_outline(topic_text)
