from fastapi import APIRouter
from app.stats.utils import get_stats

router = APIRouter()

@router.get("/stats")
def read_stats():
    return get_stats()