"""LangGraph construction for the RAG workflow."""

from langgraph.graph import END, StateGraph

from agents.answer_grader import grade_answer
from agents.generator import generate_answer
from agents.input_guard import classify_input
from tools.factory import retrieve
from workflows.dependencies import get_checkpointer
from workflows.state import AgentState


# --- Routing ---

def route_after_classify(state: AgentState) -> str:
    """Stops early when the input guard rejected the question."""
    return "retrieve" if state.get("in_scope") else "end"


def route_after_retrieve(state: AgentState) -> str:
    """Stops early when retrieval found nothing to ground an answer in."""
    return "generate" if state.get("context") else "end"


def route_after_grading(state: AgentState) -> str:
    """Regenerates while the output guard reports an ungrounded answer."""
    return "end" if state.get("is_valid") else "generate"


# --- Graph Construction ---

def create_graph():
    """Build and compile the RAG workflow."""
    workflow = StateGraph(AgentState)

    workflow.add_node("classify_input", classify_input)
    workflow.add_node("retrieve", retrieve)
    workflow.add_node("generate", generate_answer)
    workflow.add_node("grade_answer", grade_answer)
    workflow.set_entry_point("classify_input")

    workflow.add_conditional_edges(
        "classify_input",
        route_after_classify,
        {"end": END, "retrieve": "retrieve"},
    )
    workflow.add_conditional_edges(
        "retrieve",
        route_after_retrieve,
        {"end": END, "generate": "generate"},
    )
    workflow.add_edge("generate", "grade_answer")
    workflow.add_conditional_edges(
        "grade_answer",
        route_after_grading,
        {"end": END, "generate": "generate"},
    )

    return workflow.compile(checkpointer=get_checkpointer())


# LangGraph Studio imports this compiled graph directly.
graph = create_graph()
