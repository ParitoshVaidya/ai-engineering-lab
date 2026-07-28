"""
state.py
--------
LangGraph state schema for the RAG workflow.
"""

from typing import NotRequired, TypedDict


class AgentState(TypedDict):
    """LangGraph State definition."""
    question: str
    context: NotRequired[list[str]]
    answer: NotRequired[str]
    in_scope: NotRequired[bool]
    is_valid: NotRequired[bool]
    error_msg: NotRequired[str]
    retry_count: NotRequired[int]
