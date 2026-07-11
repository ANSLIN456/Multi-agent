"""
Central configuration for the multi-agent system.
Change OLLAMA_MODEL here if you want to use a different local model.
"""

# Model that powers every agent. Must already be pulled via `ollama pull <name>`.
OLLAMA_MODEL = "qwen2.5:7b"

# Ollama server address (default is fine for local installs)
OLLAMA_BASE_URL = "http://localhost:11434"

# Lower temperature = more consistent/deterministic agent behavior.
# Orchestrator/Reviewer need consistency (routing, judging), Coder/Researcher can be a bit more creative.
TEMPERATURES = {
    "orchestrator": 0.0,
    "planner": 0.3,
    "researcher": 0.3,
    "coder": 0.2,
    "data_analyst": 0.1,
    "reviewer": 0.0,
    "aggregator": 0.2,
}

# Safety limits
CODE_EXECUTION_TIMEOUT_SECONDS = 15
MAX_SEARCH_RESULTS = 5
MEMORY_FILE = "memory_store/shared_memory.json"
