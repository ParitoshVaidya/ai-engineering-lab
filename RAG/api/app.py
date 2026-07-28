"""FastAPI entry point for the RAG service."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api import health, query
from config.settings import settings

app = FastAPI(
    title="RAG System",
    version="1.0.0",
    description="Retrieval-Augmented Generation for GST and Indian taxation.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)

# Include Routes
app.include_router(query.router, prefix="/api", tags=["RAG"])
app.include_router(health.router, prefix="/api", tags=["Health"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api.app:app", host="0.0.0.0", port=8000)
