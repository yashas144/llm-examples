import os

from dotenv import load_dotenv
import streamlit as st

from langchain.agents import initialize_agent, AgentType
from langchain.agents.mrkl.output_parser import MRKLOutputParser
from langchain.callbacks import StreamlitCallbackHandler
from langchain.chat_models import ChatOpenAI
from langchain.schema import HumanMessage
from langchain.tools import DuckDuckGoSearchRun
from langchain_core.agents import AgentFinish
from langchain_core.exceptions import OutputParserException

load_dotenv()

GROQ_BASE_URL = "https://api.groq.com/openai/v1"
GROQ_MODEL = "openai/gpt-oss-120b"
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()

# gpt-oss answers in prose unless told not to use its built-in tool caller.
# A bare paragraph is still a finished answer, not another agent step.
FORMAT_INSTRUCTIONS = """Do not use function calling. Reply in plain text only.
Use the following format:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

Every reply must contain either Action and Action Input, or Final Answer.
Do not answer with a bare paragraph.
When the question asks for a fact, a date, a name, or current events, search before the final answer."""


class PlainTextReActParser(MRKLOutputParser):
    """Accept a direct answer instead of retrying it as a parsing error."""

    def parse(self, text: str):
        try:
            return super().parse(text)
        except OutputParserException:
            cleaned = text.strip()
            if not cleaned:
                raise
            return AgentFinish({"output": cleaned}, cleaned)


class GroqChatOpenAI(ChatOpenAI):
    """Retry once in plain text when Groq rejects a hidden tool call."""

    def _generate(self, messages, stop=None, run_manager=None, stream=None, **kwargs):
        try:
            return super()._generate(
                messages, stop=stop, run_manager=run_manager, stream=stream, **kwargs
            )
        except Exception as exc:
            if "called a tool" not in str(exc):
                raise
            messages = list(messages) + [
                HumanMessage(
                    content=(
                        "Do not call tools. Reply in plain text with either "
                        "Action and Action Input, or Final Answer."
                    )
                )
            ]
            return super()._generate(
                messages, stop=stop, run_manager=run_manager, stream=False, **kwargs
            )


with st.sidebar:
    "[View the source code](https://github.com/streamlit/llm-examples/blob/main/pages/2_Chat_with_search.py)"
    "[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/streamlit/llm-examples?quickstart=1)"

st.title("🔎 LangChain - Chat with search")

"""
In this example, we're using `StreamlitCallbackHandler` to display the thoughts and actions of an agent in an interactive Streamlit app.
Try more LangChain 🤝 Streamlit Agent examples at [github.com/langchain-ai/streamlit-agent](https://github.com/langchain-ai/streamlit-agent).
"""

if not GROQ_API_KEY:
    st.info("Set GROQ_API_KEY in .env to continue.")

if "messages" not in st.session_state:
    st.session_state["messages"] = [
        {
            "role": "assistant",
            "content": "Hi, I'm a chatbot who can search the web. How can I help you?",
        }
    ]

for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

if prompt := st.chat_input(placeholder="Who won the Women's U.S. Open in 2018?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)

    if not GROQ_API_KEY:
        st.stop()

    llm = GroqChatOpenAI(
        model_name=GROQ_MODEL,
        openai_api_key=GROQ_API_KEY,
        openai_api_base=GROQ_BASE_URL,
        streaming=True,
        temperature=0,
        model_kwargs={"reasoning_effort": "low"},
    )
    search = DuckDuckGoSearchRun(name="Search")
    search_agent = initialize_agent(
        [search],
        llm,
        agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
        handle_parsing_errors=True,
        agent_kwargs={
            "format_instructions": FORMAT_INSTRUCTIONS,
            "output_parser": PlainTextReActParser(),
        },
    )
    with st.chat_message("assistant"):
        st_cb = StreamlitCallbackHandler(st.container(), expand_new_thoughts=False)
        response = search_agent.run(prompt, callbacks=[st_cb])
        st.session_state.messages.append({"role": "assistant", "content": response})
        st.write(response)
