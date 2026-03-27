from fastapi import APIRouter, HTTPException

from app.connectors.registry import connector_registry
from app.logging_config import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/api")


@router.get("/search")
async def search_tracks(q: str, limit: int = 10):
    if not q.strip():
        raise HTTPException(status_code=400, detail="Search query cannot be empty")
    logger.info("Search request", extra={"query": q, "limit": limit})
    results = await connector_registry.search_all(q.strip(), limit)
    return {"results": [r.model_dump() for r in results]}
