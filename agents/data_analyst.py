"""
Data Analyst Agent: writes pandas code against a provided CSV and executes it.
"""

import re
from llm import get_llm
from state import AgentState
from tools.code_tool import run_python_code

SYSTEM_PROMPT = """You are a data analysis agent. You are given a task and the path
to a CSV file. Write a complete, runnable Python script using pandas that loads the
CSV from the given path and answers the task, printing results with print().
Output ONLY a single Python code block (```python ... ```), no other text."""


def _extract_code(text: str) -> str:
    match = re.search(r"```python\s*(.*?)```", text, re.DOTALL)
    if match:
        return match.group(1).strip()
    match = re.search(r"```\s*(.*?)```", text, re.DOTALL)
    if match:
        return match.group(1).strip()
    return text.strip()


def data_analyst_node(state: AgentState) -> AgentState:
    task = state["task"]
    csv_path = state.get("csv_path", "")

    llm = get_llm("data_analyst")
    response = llm.invoke(
        [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Task: {task}\nCSV path: {csv_path}"},
        ]
    )

    code = _extract_code(response.content)
    result = run_python_code(code)

    trace = state.get("trace", [])
    trace.append(f"[data_analyst] executed, success={result['success']}")

    return {
        **state,
        "data_result": {"code": code, **result},
        "current_index": state.get("current_index", 0) + 1,
        "trace": trace,
    }
