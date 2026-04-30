"""
models.py
---------
Schema definitions and state types for the Production RAG System.
"""

from typing import TypedDict, List


class AgentState(TypedDict):
    """LangGraph State definition."""
    question: str
    context: List[str]
    answer: str
    is_valid: bool
    error_msg: str
    retry_count: int
