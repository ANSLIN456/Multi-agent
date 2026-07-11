"""
Wires all agent nodes into a LangGraph StateGraph.

Flow:
    orchestrator -> [dynamic sequence of chosen specialists] -> reviewer -> aggregator -> END

The dynamic sequencing is done with a conditional edge (`route_next`) that
looks at state["agents_needed"] and state["current_index"] to decide which
specialist runs next, looping back through the same router after each one
until all planned agents have run.
"""

from langgraph.graph import StateGraph, END

from state import AgentState
from agents.orchestrator import orchestrator_node
from agents.researcher import researcher_node
from agents.coder import coder_node
from agents.data_analyst import data_analyst_node
from agents.reviewer import reviewer_node
from agents.aggregator import aggregator_node

AGENT_NODE_NAMES = {
    "researcher": "researcher",
    "coder": "coder",
    "data_analyst": "data_analyst",
}


def route_next(state: AgentState) -> str:
    """Conditional edge: decide which specialist runs next, or move to reviewer."""
    agents_needed = state.get("agents_needed", [])
    idx = state.get("current_index", 0)
    if idx >= len(agents_needed):
        return "reviewer"
    return AGENT_NODE_NAMES[agents_needed[idx]]


def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("orchestrator", orchestrator_node)
    graph.add_node("researcher", researcher_node)
    graph.add_node("coder", coder_node)
    graph.add_node("data_analyst", data_analyst_node)
    graph.add_node("reviewer", reviewer_node)
    graph.add_node("aggregator", aggregator_node)

    graph.set_entry_point("orchestrator")

    # After orchestrator (and after each specialist), route_next decides
    # what runs next — this is what creates the dynamic, task-dependent
    # sequence rather than a fixed pipeline.
    routing_map = {
        "researcher": "researcher",
        "coder": "coder",
        "data_analyst": "data_analyst",
        "reviewer": "reviewer",
    }

    graph.add_conditional_edges("orchestrator", route_next, routing_map)
    graph.add_conditional_edges("researcher", route_next, routing_map)
    graph.add_conditional_edges("coder", route_next, routing_map)
    graph.add_conditional_edges("data_analyst", route_next, routing_map)

    graph.add_edge("reviewer", "aggregator")
    graph.add_edge("aggregator", END)

    return graph.compile()
