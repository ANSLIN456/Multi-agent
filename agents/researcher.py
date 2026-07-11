"""
Researcher Agent: searches the web and produces a concise, cited summary.
"""

from llm import get_llm
from state import AgentState
from tools.search_tool import web_search

SYSTEM_PROMPT = """You are a research agent. You are given search results and a task.
Summarize the relevant findings concisely and accurately, in your own words.
Note which source each claim comes from. Do not fabricate information that
isn't in the search results."""


def researcher_node(state: AgentState) -> AgentState:
    task = state["task"]
    search_results = web_search(task)

    llm = get_llm("researcher")
    response = llm.invoke(
        [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"Task: {task}\n\nSearch results:\n{search_results}",
            },
        ]
    )

    trace = state.get("trace", [])
    trace.append("[researcher] completed")

    return {
        **state,
        "research_result": response.content,
        "current_index": state.get("current_index", 0) + 1,
        "trace": trace,
    }
