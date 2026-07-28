from fastapi import APIRouter

router = APIRouter()

@router.get("/health")
async def health_check():
    """Returns the status of the API."""
    return {"status": "healthy"}
