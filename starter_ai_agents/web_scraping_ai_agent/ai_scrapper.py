# Import the required libraries
import asyncio
import os
import sys

import streamlit as st
from langchain_openai import ChatOpenAI
from scrapegraphai.graphs import SmartScraperGraph

# On Windows `streamlit run` swaps the asyncio policy to WindowsSelectorEventLoopPolicy
# for Tornado's sake (streamlit/web/bootstrap.py::_fix_tornado_crash), and a selector
# loop cannot spawn subprocesses -- so Playwright fails to start its driver with
# NotImplementedError. Streamlit sets that policy early precisely so scripts can
# override it; Tornado's server loop already exists and keeps the loop it was built on.
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

# gpt-5 shuts down on Dec 11, 2026. OpenAI recommends gpt-6.2-sol in its place.
# Set OPENAI_MODEL to offer a different model as the first choice.
DEFAULT_OPENAI_MODEL = "gpt-6.2-sol"
OTHER_MODELS = ["gpt-4o"]

# scrapegraphai splits each page into chunks of this many tokens. The gpt-6 models
# get the 200,000-token budget scrapegraphai used for gpt-5: well under their
# input limits (922,000 tokens for gpt-6.2-sol, a 1,050,000-token context window
# for gpt-6.1-terra), and the same number of calls per page as before. gpt-4o keeps
# scrapegraphai's own 128,000. Other models get 8,192, the same fallback
# scrapegraphai uses for models it does not know.
MODEL_TOKENS = {"gpt-6.2-sol": 200_000, "gpt-6.1-terra": 200_000, "gpt-4o": 128_000}
FALLBACK_MODEL_TOKENS = 8_192


def get_openai_model_id() -> str:
    """Model id from OPENAI_MODEL, falling back to the default when unset or blank."""
    return os.getenv("OPENAI_MODEL", "").strip() or DEFAULT_OPENAI_MODEL


def get_model_options() -> list:
    """The configured model first, then the other choices, without duplicates."""
    first = get_openai_model_id()
    return [first] + [model for model in OTHER_MODELS if model != first]


def build_graph_config(api_key: str, model: str) -> dict:
    """SmartScraperGraph config with a ready OpenAI chat model.

    scrapegraphai 1.76 looks up a bare model name in its own token table, which has
    no gpt-6 entries, and it forwards a `model_tokens` setting to the OpenAI API,
    which rejects it. Passing the model as `model_instance` avoids both.
    """
    return {
        "llm": {
            "model_instance": ChatOpenAI(model=model, api_key=api_key),
            "model_tokens": MODEL_TOKENS.get(model, FALLBACK_MODEL_TOKENS),
        }
    }


# Set up the Streamlit app
st.title("Web Scrapping AI Agent 🕵️‍♂️")
st.caption("This app allows you to scrape a website using OpenAI API")

# Get OpenAI API key from user
openai_access_token = st.text_input("OpenAI API Key", type="password")

if openai_access_token:
    model = st.radio(
        "Select the model",
        get_model_options(),
        index=0,
    )
    graph_config = build_graph_config(openai_access_token, model)
    # Without this ScrapeGraphAI drops its own logger to WARNING
    # (scrapegraphai/graphs/abstract_graph.py:84-89). Every progress line it
    # writes -- `--- Executing FetchNode ---`, `Content scraped`,
    # `--- Executing GenerateAnswerNode ---` -- is an INFO record, so the
    # console stays completely silent while the graph runs and there is no way
    # to tell how far it got or whether it failed.
    graph_config["verbose"] = True
    # Get the URL of the website to scrape
    url = st.text_input("Enter the URL of the website you want to scrape")
    # Get the user prompt
    user_prompt = st.text_input("What you want the AI agent to scrape from the website?")

    # Create a SmartScraperGraph object
    smart_scraper_graph = SmartScraperGraph(
        prompt=user_prompt,
        source=url,
        config=graph_config
    )
    # Scrape the website
    if st.button("Scrape"):
        with st.spinner("Fetching the page, then asking the model..."):
            result = smart_scraper_graph.run()
        st.write(result)

        # When the answer looks wrong it is usually the *input* to the model that
        # is wrong, not the model. `final_state` keeps every intermediate value,
        # so show what was fetched and what was actually handed to the LLM.
        state = smart_scraper_graph.final_state or {}
        docs = state.get("doc") or []
        html = docs[0].page_content if docs else ""
        chunks = [c for c in (state.get("parsed_doc") or []) if isinstance(c, str)]
        parsed = "\n\n".join(chunks)

        if not parsed.strip():
            st.warning(
                "The parsed text is empty, so the model was asked to answer from "
                "nothing. The page most likely renders its content with JavaScript, "
                "or the fetch landed on an error page."
            )

        with st.expander("What the model actually saw (open this if the answer looks wrong)"):
            st.write(
                f"fetched HTML: **{len(html):,}** chars → "
                f"text handed to the model: **{len(parsed):,}** chars "
                f"in **{len(chunks)}** chunk(s)"
            )
            st.text(parsed[:3000] if parsed.strip() else "(empty)")
            st.caption("Per-node time and token use")
            st.dataframe(smart_scraper_graph.get_execution_info())
