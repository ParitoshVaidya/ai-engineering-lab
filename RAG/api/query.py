from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, Field

from workflows.runner import run_flow

router = APIRouter()

class QueryRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    question: str = Field(min_length=1, max_length=4000)
    thread_id: str | None = Field(default=None, min_length=1, max_length=128)

class QueryResponse(BaseModel):
    answer: str

@router.post("/query", response_model=QueryResponse)
async def query_rag(request: QueryRequest):
    """Executes a RAG query through the LangGraph pipeline."""
    state = await run_flow(request.question, thread_id=request.thread_id)
    return {"answer": state.get("answer", "No answer generated.")}
