"""
Results Aggregator Agent: combines all specialist outputs and the
reviewer's notes into one coherent final answer for the user.
"""

from llm import get_llm
from state import AgentState

SYSTEM_PROMPT = """You are the final aggregator. Combine the specialist agent outputs
and the reviewer's notes into a single, clear, well-organized answer for the user.
Present code in code blocks. Mention any caveats the reviewer raised. Don't repeat
raw stdout/stderr dumps verbatim if they're long — summarize what happened."""


def aggregator_node(state: AgentState) -> AgentState:
    task = state["task"]
    parts = [f"Task: {task}"]

    if state.get("research_result"):
        parts.append(f"\nResearch findings:\n{state['research_result']}")
    if state.get("code_result"):
        cr = state["code_result"]
        parts.append(
            f"\nCode:\n```python\n{cr['code']}\n```\nExecution result: "
            f"{'success' if cr['success'] else 'FAILED'}\nOutput: {cr['stdout'] or cr['stderr']}"
        )
    if state.get("data_result"):
        dr = state["data_result"]
        parts.append(
            f"\nData analysis code:\n```python\n{dr['code']}\n```\nExecution result: "
            f"{'success' if dr['success'] else 'FAILED'}\nOutput: {dr['stdout'] or dr['stderr']}"
        )
    if state.get("review_notes"):
        parts.append(f"\nReviewer notes:\n{state['review_notes']}")

    llm = get_llm("aggregator")
    response = llm.invoke(
        [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": "\n".join(parts)},
        ]
    )

    memory = state.get("memory", {})
    memory[task] = response.content

    trace = state.get("trace", [])
    trace.append("[aggregator] completed")

    return {**state, "final_output": response.content, "memory": memory, "trace": trace}
