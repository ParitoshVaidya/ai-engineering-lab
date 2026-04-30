from fastapi import APIRouter
from app.schemas.state import AgentState
from app.services.rag_pipeline import run_pipeline
from pydantic import BaseModel

router = APIRouter()

class QueryRequest(BaseModel):
    question: str
    thread_id: str = "default"

class QueryResponse(BaseModel):
    answer: str

@router.post("/query", response_model=QueryResponse)
async def query_rag(request: QueryRequest):
    """Executes a RAG query through the LangGraph pipeline."""
    config = {"configurable": {"thread_id": request.thread_id}}
    state = run_pipeline(request.question, config=config)
    return {"answer": state.get("answer", "No answer generated.")}
