from fastapi import APIRouter, HTTPException

from app.connectors.registry import connector_registry
from app.logging_config import get_logger
from app.services.room_manager import room_manager

logger = get_logger(__name__)

router = APIRouter(prefix="/api")


@router.post("/rooms", status_code=201)
async def create_room():
    room = await room_manager.create_room()
    logger.info("Room created via API", extra={"room_id": room.room_id})
    return {
        "room_id": room.room_id,
        "created_at": room.created_at.isoformat(),
    }


@router.get("/rooms/{room_id}")
async def get_room(room_id: str):
    room = room_manager.get_room(room_id.upper())
    if not room:
        logger.info("Room not found", extra={"room_id": room_id})
        raise HTTPException(status_code=404, detail="Room not found")
    return {
        "room_id": room.room_id,
        "user_count": len(room.connected_users),
        "current_track": room.current_track.model_dump() if room.current_track else None,
    }


@router.get("/search")
async def search_tracks(q: str, limit: int = 10):
    if not q.strip():
        raise HTTPException(status_code=400, detail="Search query cannot be empty")
    logger.info("Search request", extra={"query": q, "limit": limit})
    results = await connector_registry.search_all(q.strip(), limit)
    return {"results": [r.model_dump() for r in results]}
