"""
Orchestrator Agent: reads the user's task and decides which specialist
agents are needed and in what order. This is the "Plans, Delegates,
Monitors" box in the architecture diagram.
"""

from llm import get_llm, extract_json
from state import AgentState

VALID_AGENTS = {"researcher", "coder", "data_analyst"}

SYSTEM_PROMPT = """You are an orchestrator that decomposes a user's task into a plan.

Available specialist agents:
- researcher: searches the web and summarizes information
- coder: writes and executes Python code
- data_analyst: analyzes a CSV dataset with pandas (only choose this if a CSV file is relevant to the task)

Given the user's task, decide which agents are needed and in what order they should run.
A task can need one, two, or all three agents. Order matters (e.g. research before coding
if the code needs facts first).

Respond with ONLY a JSON object, no other text:
{"agents_needed": ["researcher", "coder"], "reasoning": "one sentence explaining the plan"}
"""


def orchestrator_node(state: AgentState) -> AgentState:
    llm = get_llm("orchestrator")
    task = state["task"]
    has_csv = bool(state.get("csv_path"))

    user_prompt = f"Task: {task}\nCSV dataset provided: {has_csv}"

    response = llm.invoke(
        [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ]
    )

    try:
        parsed = extract_json(response.content)
        agents_needed = [a for a in parsed.get("agents_needed", []) if a in VALID_AGENTS]
        reasoning = parsed.get("reasoning", "")
    except (ValueError, KeyError):
        # Fallback: if the model didn't return clean JSON, default to coder
        # so the system still produces something useful.
        agents_needed = ["coder"]
        reasoning = "Fallback plan: could not parse orchestrator output."

    if not agents_needed:
        agents_needed = ["coder"]

    trace = state.get("trace", [])
    trace.append(f"[orchestrator] plan={agents_needed} reasoning={reasoning}")

    return {
        **state,
        "agents_needed": agents_needed,
        "current_index": 0,
        "reasoning": reasoning,
        "trace": trace,
    }
