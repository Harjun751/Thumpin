import asyncio
import uuid
from datetime import datetime, timezone

from fastapi import WebSocket, WebSocketDisconnect

from app.connectors.registry import connector_registry
from app.logging_config import get_logger
from app.models.room import Room
from app.models.track import Source, Track
from app.services.room_manager import room_manager

logger = get_logger(__name__)

_MAX_CONSECUTIVE_FAILURES = 3


# ---------------------------------------------------------------------------
# Connection manager
# ---------------------------------------------------------------------------


class ConnectionManager:
    """Tracks active WebSocket connections keyed by room_id → user_id → WebSocket."""

    def __init__(self) -> None:
        self._connections: dict[str, dict[str, WebSocket]] = {}

    async def connect(self, room_id: str, websocket: WebSocket) -> str:
        await websocket.accept()
        user_id = str(uuid.uuid4())
        self._connections.setdefault(room_id, {})[user_id] = websocket
        await room_manager.add_user(room_id, user_id)
        logger.info(
            "Client connected",
            extra={
                "room_id": room_id,
                "user_id": user_id,
                "user_count": len(self._connections[room_id]),
            },
        )
        return user_id

    async def disconnect(self, room_id: str, user_id: str) -> None:
        room_conns = self._connections.get(room_id, {})
        room_conns.pop(user_id, None)
        if not room_conns and room_id in self._connections:
            del self._connections[room_id]
        await room_manager.remove_user(room_id, user_id)
        logger.info("Client disconnected", extra={"room_id": room_id, "user_id": user_id})

    async def broadcast(self, room_id: str, message: dict, exclude: str | None = None) -> None:
        for uid, ws in list(self._connections.get(room_id, {}).items()):
            if uid == exclude:
                continue
            try:
                await ws.send_json(message)
            except Exception:
                pass  # Stale connection — next disconnect event will clean up

    async def send_to(self, room_id: str, user_id: str, message: dict) -> None:
        ws = self._connections.get(room_id, {}).get(user_id)
        if ws:
            try:
                await ws.send_json(message)
            except Exception:
                pass


connection_manager = ConnectionManager()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def calculate_current_position(room: Room) -> int:
    """Return the estimated playback position in ms, accounting for elapsed time."""
    if not room.playback.is_playing:
        return room.playback.position_ms
    elapsed_ms = int(
        (datetime.now(timezone.utc) - room.playback.last_sync_at).total_seconds() * 1000
    )
    current = room.playback.position_ms + elapsed_ms
    if room.current_track:
        return min(current, room.current_track.duration_ms)
    return max(current, 0)


def _track_to_dict(track: Track, include_stream_url: bool = True) -> dict:
    data = track.model_dump()
    if not include_stream_url:
        data.pop("stream_url", None)
    return data


async def _get_stream_url(room_id: str, track: Track) -> str | None:
    """Resolve the audio stream URL via the matching connector. Returns None on failure."""
    connector = connector_registry.get_connector_for_source(track.source)
    if not connector:
        logger.error(
            "No connector for source",
            extra={"room_id": room_id, "source": track.source.value},
        )
        return None
    try:
        stream_info = await connector.get_stream_url(track.source_id)
        return stream_info.url
    except Exception as exc:
        logger.error(
            "Stream URL extraction failed",
            extra={"room_id": room_id, "track_id": track.id, "error": str(exc)},
        )
        return None


# ---------------------------------------------------------------------------
# Initial state push
# ---------------------------------------------------------------------------


async def send_room_state(room_id: str, user_id: str) -> None:
    """Push full room state to a newly connected client (supports mid-track join)."""
    room = room_manager.get_room(room_id)
    if not room:
        return
    current_position = calculate_current_position(room)
    await connection_manager.send_to(
        room_id,
        user_id,
        {
            "type": "room_state",
            "room_id": room_id,
            "current_track": (
                _track_to_dict(room.current_track, include_stream_url=True)
                if room.current_track
                else None
            ),
            "playback": {
                "is_playing": room.playback.is_playing,
                "position_ms": current_position,
            },
            "queue": [_track_to_dict(t, include_stream_url=False) for t in room.queue],
        },
    )


# ---------------------------------------------------------------------------
# Track lifecycle (called while holding the room lock)
# ---------------------------------------------------------------------------


async def _start_current_track(room_id: str, room: Room, failures: int = 0) -> None:
    """Extract stream URL for room.current_track and broadcast track_changed.

    Must be called while holding the room lock (via room_manager.get_room_lock).
    yt-dlp extraction awaits in-place; the lock is held throughout so concurrent
    messages for this room queue up — correct behaviour for track loading.
    """
    if not room.current_track:
        return

    track = room.current_track
    logger.info("Starting track", extra={"room_id": room_id, "track_id": track.id, "title": track.title})

    stream_url = await _get_stream_url(room_id, track)

    if not stream_url:
        await connection_manager.broadcast(
            room_id,
            {"type": "error", "message": f"Failed to load track: {track.title}", "track_id": track.id},
        )
        logger.warning(
            "Track load failed, auto-advancing",
            extra={"room_id": room_id, "track_id": track.id, "consecutive_failures": failures + 1},
        )
        if failures + 1 >= _MAX_CONSECUTIVE_FAILURES:
            logger.error("Max consecutive failures, stopping playback", extra={"room_id": room_id})
            room.current_track = None
            room.playback.is_playing = False
            await connection_manager.broadcast(room_id, {"type": "track_changed", "track": None, "position_ms": 0})
            return
        await _advance_track(room_id, room, failures=failures + 1)
        return

    track.stream_url = stream_url
    room.playback.is_playing = True
    room.playback.position_ms = 0
    room.playback.last_sync_at = datetime.now(timezone.utc)

    await connection_manager.broadcast(
        room_id,
        {
            "type": "track_changed",
            "track": _track_to_dict(track, include_stream_url=True),
            "position_ms": 0,
        },
    )

    # Schedule pre-caching for the next queued track.
    # create_task runs after the lock is released (no await follows inside the lock block).
    if room.queue:
        asyncio.create_task(_precache_track(room_id, room.queue[0].id))


async def _advance_track(room_id: str, room: Room, failures: int = 0) -> None:
    """Pop next track from queue and start it. Must be called while holding the room lock."""
    if not room.queue:
        room.current_track = None
        room.playback.is_playing = False
        room.playback.position_ms = 0
        logger.info("Queue exhausted, playback stopped", extra={"room_id": room_id})
        await connection_manager.broadcast(room_id, {"type": "track_changed", "track": None, "position_ms": 0})
        return

    room.current_track = room.queue.pop(0)
    await connection_manager.broadcast(
        room_id,
        {"type": "queue_updated", "queue": [_track_to_dict(t, include_stream_url=False) for t in room.queue]},
    )
    await _start_current_track(room_id, room, failures=failures)


# ---------------------------------------------------------------------------
# Pre-caching (background task — runs without the room lock for extraction)
# ---------------------------------------------------------------------------


async def _precache_track(room_id: str, track_id: str) -> None:
    """Background task: extract the stream URL for the next queued track ahead of time."""
    logger.info("Pre-caching track", extra={"room_id": room_id, "track_id": track_id})

    # Best-effort read — if the queue changes before we acquire the lock below, we handle it there
    room = room_manager.get_room(room_id)
    if not room:
        return
    track = next((t for t in room.queue if t.id == track_id), None)
    if not track or track.stream_url:
        return  # Already cached or removed from queue

    stream_url = await _get_stream_url(room_id, track)
    if not stream_url:
        logger.warning("Pre-cache failed", extra={"room_id": room_id, "track_id": track_id})
        return

    async with room_manager.get_room_lock(room_id):
        room = room_manager.get_room(room_id)
        if not room:
            return
        queued = next((t for t in room.queue if t.id == track_id), None)
        if not queued:
            return  # Track was removed while we were extracting
        queued.stream_url = stream_url

    await connection_manager.broadcast(
        room_id,
        {"type": "prefetch", "track": {"id": track_id, "stream_url": stream_url}},
    )
    logger.info("Pre-cache complete", extra={"room_id": room_id, "track_id": track_id})


# ---------------------------------------------------------------------------
# Message handlers (called while holding the room lock)
# ---------------------------------------------------------------------------


async def _handle_pause(room_id: str, room: Room) -> None:
    if not room.playback.is_playing:
        return
    room.playback.position_ms = calculate_current_position(room)
    room.playback.is_playing = False
    room.playback.last_sync_at = datetime.now(timezone.utc)
    logger.info("Playback paused", extra={"room_id": room_id, "position_ms": room.playback.position_ms})
    await connection_manager.broadcast(
        room_id,
        {"type": "playback_command", "action": "pause", "position_ms": room.playback.position_ms},
    )


async def _handle_resume(room_id: str, room: Room) -> None:
    if room.playback.is_playing or not room.current_track:
        return
    room.playback.is_playing = True
    room.playback.last_sync_at = datetime.now(timezone.utc)
    logger.info("Playback resumed", extra={"room_id": room_id, "position_ms": room.playback.position_ms})
    await connection_manager.broadcast(
        room_id,
        {"type": "playback_command", "action": "resume", "position_ms": room.playback.position_ms},
    )


async def _handle_queue_add(room_id: str, room: Room, data: dict) -> None:
    try:
        source = Source(data["source"])
    except (KeyError, ValueError) as exc:
        logger.warning("Invalid source in queue_add", extra={"room_id": room_id, "error": str(exc)})
        return

    track = Track(
        id=str(uuid.uuid4()),
        source=source,
        source_id=data.get("source_id", ""),
        title=data.get("title", "Unknown"),
        artist=data.get("artist", "Unknown"),
        album=data.get("album", ""),
        duration_ms=int(data.get("duration_ms", 0)),
        thumbnail_url=data.get("thumbnail_url", ""),
    )

    if room.current_track is None:
        room.current_track = track
        logger.info("Track auto-started", extra={"room_id": room_id, "track_id": track.id})
        await _start_current_track(room_id, room)
    else:
        room.queue.append(track)
        logger.info(
            "Track queued",
            extra={"room_id": room_id, "track_id": track.id, "queue_length": len(room.queue)},
        )
        await connection_manager.broadcast(
            room_id,
            {"type": "queue_updated", "queue": [_track_to_dict(t, include_stream_url=False) for t in room.queue]},
        )


async def _handle_queue_remove(room_id: str, room: Room, data: dict) -> None:
    track_id = data.get("track_id")
    original_len = len(room.queue)
    room.queue = [t for t in room.queue if t.id != track_id]
    if len(room.queue) < original_len:
        logger.info("Track removed from queue", extra={"room_id": room_id, "track_id": track_id})
        await connection_manager.broadcast(
            room_id,
            {"type": "queue_updated", "queue": [_track_to_dict(t, include_stream_url=False) for t in room.queue]},
        )


async def _handle_queue_reorder(room_id: str, room: Room, data: dict) -> None:
    track_id = data.get("track_id")
    new_index = data.get("new_index")
    if track_id is None or new_index is None:
        return

    track = next((t for t in room.queue if t.id == track_id), None)
    if not track:
        return

    room.queue.remove(track)
    clamped = max(0, min(int(new_index), len(room.queue)))
    room.queue.insert(clamped, track)
    logger.info("Queue reordered", extra={"room_id": room_id, "track_id": track_id, "new_index": clamped})
    await connection_manager.broadcast(
        room_id,
        {"type": "queue_updated", "queue": [_track_to_dict(t, include_stream_url=False) for t in room.queue]},
    )


# ---------------------------------------------------------------------------
# Top-level message dispatcher
# ---------------------------------------------------------------------------


async def handle_client_message(room_id: str, user_id: str, data: dict) -> None:
    msg_type = data.get("type")
    logger.info("WS message", extra={"room_id": room_id, "user_id": user_id, "type": msg_type})

    async with room_manager.get_room_lock(room_id):
        room = room_manager.get_room(room_id)
        if not room:
            return

        if msg_type == "pause":
            await _handle_pause(room_id, room)
        elif msg_type == "resume":
            await _handle_resume(room_id, room)
        elif msg_type in ("skip", "track_ended"):
            await _advance_track(room_id, room)
        elif msg_type == "queue_add":
            await _handle_queue_add(room_id, room, data)
        elif msg_type == "queue_remove":
            await _handle_queue_remove(room_id, room, data)
        elif msg_type == "queue_reorder":
            await _handle_queue_reorder(room_id, room, data)
        else:
            logger.warning(
                "Unknown WS message type",
                extra={"room_id": room_id, "user_id": user_id, "type": msg_type},
            )
