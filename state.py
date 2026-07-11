"""
Shared state that flows through every node in the graph.
Every agent reads from and writes to this single dict-like object,
which is how they 'communicate' with each other (the Shared Memory /
Knowledge Base block in the architecture diagram).
"""

from typing import TypedDict, List, Optional, Dict, Any


class AgentState(TypedDict, total=False):
    # --- input ---
    task: str                     # the original user request
    csv_path: Optional[str]       # optional dataset path for the data analyst

    # --- orchestrator output ---
    agents_needed: List[str]      # e.g. ["researcher", "coder"]
    current_index: int            # pointer into agents_needed, used for routing
    reasoning: str                # why the orchestrator chose this plan

    # --- specialist outputs ---
    research_result: Optional[str]
    code_result: Optional[Dict[str, Any]]   # {"code": ..., "stdout": ..., "stderr": ...}
    data_result: Optional[Dict[str, Any]]   # {"code": ..., "stdout": ..., "stderr": ...}

    # --- review + final ---
    review_notes: Optional[str]
    final_output: Optional[str]

    # --- persistent shared memory (carried across steps / sessions) ---
    memory: Dict[str, Any]

    # --- trace, useful for debugging/demo ---
    trace: List[str]
