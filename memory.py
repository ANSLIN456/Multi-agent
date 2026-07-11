"""
Shared Memory / Knowledge Base from the architecture diagram.

Two layers:
1. In-run memory: the `memory` dict inside AgentState, passed node to node.
2. Cross-run memory: persisted to a JSON file so the system can recall
   context from previous sessions (e.g. "what did we build last time").
"""

import json
import os
from typing import Any, Dict
from config import MEMORY_FILE


def load_memory() -> Dict[str, Any]:
    if not os.path.exists(MEMORY_FILE):
        return {}
    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return {}


def save_memory(memory: Dict[str, Any]) -> None:
    os.makedirs(os.path.dirname(MEMORY_FILE), exist_ok=True)
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(memory, f, indent=2, default=str)


def remember(memory: Dict[str, Any], key: str, value: Any) -> Dict[str, Any]:
    memory[key] = value
    return memory
