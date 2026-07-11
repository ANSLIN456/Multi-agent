"""
Coder Agent: writes Python code for the task and executes it via the
code_tool, feeding research context in if the researcher already ran.
"""

import re
from llm import get_llm
from state import AgentState
from tools.code_tool import run_python_code

SYSTEM_PROMPT = """You are a coding agent. Write a complete, runnable Python script
that accomplishes the task. Output ONLY a single Python code block (```python ... ```),
no other text. The script should print its results using print() so the output is visible."""


def _extract_code(text: str) -> str:
    match = re.search(r"```python\s*(.*?)```", text, re.DOTALL)
    if match:
        return match.group(1).strip()
    match = re.search(r"```\s*(.*?)```", text, re.DOTALL)
    if match:
        return match.group(1).strip()
    return text.strip()


def coder_node(state: AgentState) -> AgentState:
    task = state["task"]
    context = ""
    if state.get("research_result"):
        context = f"\n\nRelevant research (use as background context):\n{state['research_result']}"

    llm = get_llm("coder")
    response = llm.invoke(
        [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Task: {task}{context}"},
        ]
    )

    code = _extract_code(response.content)
    result = run_python_code(code)

    trace = state.get("trace", [])
    trace.append(f"[coder] executed, success={result['success']}")

    return {
        **state,
        "code_result": {"code": code, **result},
        "current_index": state.get("current_index", 0) + 1,
        "trace": trace,
    }
