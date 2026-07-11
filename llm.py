"""
Thin wrapper around ChatOllama so every agent gets a consistently configured
LLM without repeating boilerplate, plus a helper to coax reliable JSON out
of local models (which are less consistent about JSON-only output than
hosted frontier models).
"""

import json
import re
from langchain_ollama import ChatOllama
from config import OLLAMA_MODEL, OLLAMA_BASE_URL, TEMPERATURES


def get_llm(agent_name: str) -> ChatOllama:
    return ChatOllama(
        model=OLLAMA_MODEL,
        base_url=OLLAMA_BASE_URL,
        temperature=TEMPERATURES.get(agent_name, 0.2),
    )


def extract_json(text: str) -> dict:
    """
    Local models often wrap JSON in markdown fences or add stray commentary.
    This pulls out the first {...} block and parses it, raising a clear
    error if nothing usable is found.
    """
    text = text.strip()
    text = re.sub(r"^```(json)?", "", text.strip())
    text = re.sub(r"```$", "", text.strip())
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise ValueError(f"No JSON object found in model output:\n{text}")
    return json.loads(match.group(0))
