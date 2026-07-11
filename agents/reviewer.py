"""
Reviewer Agent: checks the outputs of whichever specialists ran, flags
errors (e.g. code that failed to execute) and quality issues.
"""

from llm import get_llm
from state import AgentState

SYSTEM_PROMPT = """You are a reviewer agent. You are shown the outputs produced by
other agents for a task. Check them for correctness, completeness, and errors
(e.g. code that failed, execution errors, or research that doesn't answer the task).
Give a short, specific review: what's good, what's wrong or missing, and whether
the results are usable as-is. Be concise (3-5 sentences)."""


def reviewer_node(state: AgentState) -> AgentState:
    task = state["task"]
    parts = [f"Task: {task}"]

    if state.get("research_result"):
        parts.append(f"\nResearch output:\n{state['research_result']}")
    if state.get("code_result"):
        cr = state["code_result"]
        parts.append(
            f"\nCode output:\n```python\n{cr['code']}\n```\nstdout: {cr['stdout']}\nstderr: {cr['stderr']}"
        )
    if state.get("data_result"):
        dr = state["data_result"]
        parts.append(
            f"\nData analysis output:\n```python\n{dr['code']}\n```\nstdout: {dr['stdout']}\nstderr: {dr['stderr']}"
        )

    llm = get_llm("reviewer")
    response = llm.invoke(
        [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": "\n".join(parts)},
        ]
    )

    trace = state.get("trace", [])
    trace.append("[reviewer] completed")

    return {**state, "review_notes": response.content, "trace": trace}
