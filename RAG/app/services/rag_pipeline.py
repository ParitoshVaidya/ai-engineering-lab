"""
rag_pipeline.py
---------------
Core orchestration for the RAG agent using LangGraph.
"""

from langgraph.graph import StateGraph, END
from app.models import AgentState
from app.config import get_checkpointer
from app.prompts.templates import AGENT_SYSTEM_PROMPT, FALLBACK_ERROR_MESSAGE
from app.services.llm_service import llm_agent
from app.services.query_router import classify_input
from app.services.document_grader import grade_answer
from app.retrieval.hybrid_retriever import retrieve
from app.config import get_semantic_cache


def generate(state: AgentState):
    """Generates an answer based on prompt context."""
    # Check retry count logic
    retry_count = state.get("retry_count", 0)
    
    if retry_count >= 3:
        return {
            "answer": FALLBACK_ERROR_MESSAGE,
            "is_valid": True # break out of the loop
        }
        
    formatted_context = "\n\n".join(state.get('context', []))
    prompt = AGENT_SYSTEM_PROMPT.format(
        context=formatted_context,
        question=state['question']
    )
    response_content = llm_agent(prompt)
    return {
        "answer": response_content,
        "retry_count": retry_count + 1
    }


# --- Graph Construction ---

def create_pipeline():
    """Builds and compiles the RAG pipeline graph."""
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("classify_input", classify_input)
    workflow.add_node("retrieve", retrieve)
    workflow.add_node("generate", generate)
    workflow.add_node("grade_answer", grade_answer)
    
    # Entry Point
    workflow.set_entry_point("classify_input")
    
    # Conditional Edges
    workflow.add_conditional_edges(
        "classify_input",
        lambda x: "end" if x["is_valid"] else "retrieve",
        {"end": END, "retrieve": "retrieve"}
    )
    
    workflow.add_edge("retrieve", "generate")
    workflow.add_edge("generate", "grade_answer")
    
    workflow.add_conditional_edges(
        "grade_answer",
        lambda x: "end" if x["is_valid"] else "generate",
        {"end": END, "generate": "generate"}
    )
    
    # Use Checkpointer via Factory
    checkpointer = get_checkpointer()
    
    # Compile
    return workflow.compile(checkpointer=checkpointer)


# Export the compiled app
app = create_pipeline()


def run_pipeline(question: str, config: dict):
    """
    Wraps the LangGraph pipeline with a semantic cache.
    """
    cache = get_semantic_cache()
    
    # 1. Check Cache
    cached_result = cache.get(question)
    if cached_result:
        return cached_result
        
    # 2. Run Pipeline
    result = app.invoke({
        "question": question,
        "retry_count": 0
    }, config=config)
    
    # 3. Store in Cache if valid (is_valid means either rejected or answered correctly)
    # We only cache if it has an answer and didn't hit an error.
    if result.get("is_valid") and result.get("answer"):
        cache.set(question, result)
        
    return result
