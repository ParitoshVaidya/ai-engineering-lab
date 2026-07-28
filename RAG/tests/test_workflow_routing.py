from workflows.rag import (
    route_after_classify,
    route_after_grading,
    route_after_retrieve,
)


def test_input_rejection_ends_flow() -> None:
    assert route_after_classify({"question": "hello", "in_scope": False}) == "end"


def test_context_routes_to_generation() -> None:
    state = {"question": "What is GST?", "context": ["GST context"]}
    assert route_after_retrieve(state) == "generate"


def test_missing_context_ends_flow() -> None:
    assert route_after_retrieve({"question": "What is GST?", "context": []}) == "end"


def test_invalid_answer_retries_generation() -> None:
    state = {"question": "What is GST?", "is_valid": False}
    assert route_after_grading(state) == "generate"
