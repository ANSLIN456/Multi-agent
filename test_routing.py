"""
Dry-run test: mocks get_llm so we can verify the LangGraph routing logic
(orchestrator -> dynamic specialist sequence -> reviewer -> aggregator)
works correctly WITHOUT needing Ollama installed. Run this first to sanity
check the graph before connecting a real model.
"""

import sys
from unittest.mock import patch, MagicMock

sys.path.insert(0, ".")


class FakeResponse:
    def __init__(self, content):
        self.content = content


def fake_llm_factory(plan_json, generic_text="mock response"):
    """Returns a fake llm whose .invoke() gives different canned answers
    depending on which system prompt it's called with (crude but effective
    for testing routing)."""

    def invoke(messages):
        system = messages[0]["content"]
        if "orchestrator" in system.lower() or "decompose" in system.lower():
            return FakeResponse(plan_json)
        if "python" in system.lower() and "code block" in system.lower():
            return FakeResponse("```python\nprint('hello from mock agent')\n```")
        return FakeResponse(generic_text)

    fake = MagicMock()
    fake.invoke.side_effect = invoke
    return fake


PATCH_TARGETS = [
    "agents.orchestrator.get_llm",
    "agents.researcher.get_llm",
    "agents.coder.get_llm",
    "agents.data_analyst.get_llm",
    "agents.reviewer.get_llm",
    "agents.aggregator.get_llm",
]


def run_test(plan_json, task, csv=None):
    fake = fake_llm_factory(plan_json)
    for mod in list(sys.modules):
        if mod.startswith("graph") or mod.startswith("agents."):
            del sys.modules[mod]
    patchers = [patch(target, return_value=fake) for target in PATCH_TARGETS]
    for p in patchers:
        p.start()
    try:
        from graph import build_graph

        app = build_graph()
        result = app.invoke(
            {"task": task, "csv_path": csv, "memory": {}, "trace": []}
        )
        print(f"\nTask: {task}")
        print(f"Plan executed: {result.get('agents_needed')}")
        print("Trace:")
        for line in result.get("trace", []):
            print(" ", line)
        print("Final output present:", bool(result.get("final_output")))
        assert result.get("final_output"), "No final output produced!"
        print("PASS")
    finally:
        for p in patchers:
            p.stop()


if __name__ == "__main__":
    # Test 1: multi-agent plan (researcher -> coder)
    run_test(
        '{"agents_needed": ["researcher", "coder"], "reasoning": "test"}',
        "Research X and write code for it",
    )

    # Test 2: single agent plan (coder only)
    run_test(
        '{"agents_needed": ["coder"], "reasoning": "test"}',
        "Write a script",
    )

    # Test 3: all three agents
    run_test(
        '{"agents_needed": ["researcher", "coder", "data_analyst"], "reasoning": "test"}',
        "Do everything",
        csv="dummy.csv",
    )

    print("\nAll routing tests passed.")
