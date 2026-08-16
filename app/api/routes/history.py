from fastapi import APIRouter, Query, Depends
from app.schemas.history import HistoryResponse, StatsResponse
from app.services.usage_tracker import UsageTrackerService, get_usage_tracker

router = APIRouter(tags=["history"])

@router.get("/history", response_model=HistoryResponse)
async def get_history(
    limit: int = Query(default=100, ge=1, le=1000, description="Max entries to return"),
    offset: int = Query(default=0, ge=0, description="Number of entries to skip"),
    tracker: UsageTrackerService = Depends(get_usage_tracker),
):
    result = await tracker.get_history(limit=limit, offset=offset)
    return HistoryResponse(
        success=True,
        total=result["total"],
        limit=result["limit"],
        offset=result["offset"],
        history=result["history"],
    )

@router.get("/history/stats", response_model=StatsResponse)
async def get_stats(
    tracker: UsageTrackerService = Depends(get_usage_tracker),
):
    stats = await tracker.get_stats()
    return StatsResponse(
        success=True,
        stats=stats,
    )

@router.delete("/history")
async def clear_history(
    tracker: UsageTrackerService = Depends(get_usage_tracker),
):
    await tracker.clear_history()
    return {
        "success": True,
        "message": "API usage history cleared successfully.",
    }
