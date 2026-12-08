---
name: streamlit-llm-examples
description: >-
  Build, run, and extend the Streamlit llm-examples multipage app (Chatbot,
  File Q&A, chat with search, LangChain quickstart, PromptTemplate, chat with
  feedback). Use when working in llm-examples, adding a Streamlit LLM page,
  wiring Groq or LangChain, or running Chatbot.py locally.
---

# Streamlit LLM examples

Repo root: `llm-examples/` inside the AI workspace. Entry script is `Chatbot.py`. Extra examples are numbered files in `pages/`. Streamlit serves them as one multipage app on port 8501.

Pinned runtime (`requirements.txt`): `streamlit>=1.28`, `python-dotenv`, `openai>=1.2`, `langchain==0.0.350`, `langchain-community==0.0.3`, `anthropic>=0.3.0`, `duckduckgo-search`, `trubrics>=1.4.3`, `streamlit-feedback`. Match these imports. Do not upgrade LangChain or rewrite pages onto current LangChain APIs unless the user asks.

## Run locally (Windows)

From `llm-examples`:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run Chatbot.py
```

The Groq key lives in `.env` as `GROQ_API_KEY`. `.env` is gitignored. Commit `.env.example` with an empty value. Call `load_dotenv()` and read `os.getenv("GROQ_API_KEY", "").strip()`. Do not put the key in the UI, session state, logs, or source. `load_dotenv()` does not override an existing environment variable. Optional Trubrics logging reads `TRUBRICS_EMAIL` and `TRUBRICS_PASSWORD` from `st.secrets` only.

## Page contract

Every example is one file. Keep these habits:

- Sidebar: `st.text_input(..., type="password")` plus a link to [get a Groq API key](https://console.groq.com/keys). Give the widget a unique `key` when the label could collide across pages.
- Every model call uses Groq's OpenAI-compatible chat API: base URL `https://api.groq.com/openai/v1`, model `openai/gpt-oss-120b`. The `openai` client takes `base_url`. LangChain `ChatOpenAI` takes `openai_api_base` and `model_name`. Groq does not serve the legacy text-completions API, so do not use `langchain.llms.OpenAI`.
- Missing key: `st.info("Please add your <Provider> API key to continue.")`. Chat pages call `st.stop()` before any client is created. Form pages skip the model call unless the key is set and the form was submitted.
- Title with one emoji, then a one-line `st.caption` or a short markdown blurb that names the library.
- Chat history lives in `st.session_state["messages"]` as `{"role": "user"|"assistant", "content": str}`, seeded with one assistant greeting. Render with `st.chat_message` and append both turns before displaying them.
- Do not call a model until the user has supplied a key and a prompt, file, or form submission.

| File | Interaction | Client |
|------|-------------|--------|
| `Chatbot.py` | `st.chat_input` | `OpenAI` client pointed at Groq chat completions |
| `pages/1_File_Q&A.py` | `.txt`/`.md` upload + question | Groq chat completion, article wrapped in `<article>`, `max_tokens=512` |
| `pages/2_Chat_with_search.py` | chat | `ChatOpenAI` streaming against Groq + `DuckDuckGoSearchRun` via `initialize_agent(..., AgentType.ZERO_SHOT_REACT_DESCRIPTION)`, thoughts shown with `StreamlitCallbackHandler` |
| `pages/3_Langchain_Quickstart.py` | `st.form` | `ChatOpenAI` against Groq, `temperature=0.7`, `llm.predict`, result via `st.info` |
| `pages/4_Langchain_PromptTemplate.py` | `st.form` | `ChatOpenAI` against Groq + `PromptTemplate` with `{topic}`, `llm.predict` |
| `pages/5_Chat_with_user_feedback.py` | chat + thumbs | same Groq chat call as `Chatbot.py`; `streamlit_feedback(feedback_type="thumbs")`; Trubrics save only when secrets exist |

## Add a page

1. Create `pages/<N>_<Snake_Name>.py`. `N` is the next integer. The filename stem is the sidebar label.
2. Copy the closest existing page (chat, form, or file upload). Change the sidebar widget `key`, title, and model call.
3. Read the key from the sidebar widget. Stop or skip before constructing a client when it is empty.
4. Add a case to `app_test.py` when the page is a chat or form flow that can be exercised without a network call.

## Tests

`app_test.py` uses `streamlit.testing.v1.AppTest`. Pattern:

1. `AppTest.from_file("<path>").run()` and assert no exception.
2. Submit with an empty key and assert `at.info[0].value` is the missing-key message.
3. Patch the model boundary (`openai.resources.chat.Completions.create` or `langchain.chat_models.ChatOpenAI.predict`), set the sidebar key to a fake value such as `sk-...`, submit again, and assert the rendered assistant text.

Run: `pip install -r requirements-dev.txt` then `pytest app_test.py`.

Dev tools (`requirements-dev.txt`): black 23.3.0, mypy 1.4.1, pre-commit, pytest. Format with black before finishing a page edit.
