from fastapi import APIRouter
from app.services.content_safety import get_model_status

router = APIRouter(tags=["health"])

@router.get("/health")
def health():
    return {
        "status": "ok",
        "model": get_model_status(),
    }
