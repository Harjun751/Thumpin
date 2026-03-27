---
work_package_id: WP02
title: Room Management & In-Memory State
lane: "done"
dependencies: [WP01]
base_branch: 001-thumpin-mvp-WP01
base_commit: 737bbd815490ac6aa08abd61f1cf3347a1fa2083
created_at: '2026-03-27T03:36:05.415059+00:00'
subtasks:
- T007
- T008
- T009
- T010
- T011
phase: Phase 1 - Foundation
assignee: ''
agent: "claude-opus-4-6"
shell_pid: "67808"
review_status: "approved"
reviewed_by: "Harjun751"
history:
- timestamp: '2026-03-27T02:41:36Z'
  lane: planned
  agent: system
  shell_pid: ''
  action: Prompt generated via /spec-kitty.tasks
requirement_refs:
- FR-001
- FR-002
---

# Work Package Prompt: WP02 – Room Management & In-Memory State

## ⚠️ IMPORTANT: Review Feedback Status

**Read this first if you are implementing this task!**

- **Has review feedback?**: Check the `review_status` field above. If it says `has_feedback`, scroll to the **Review Feedback** section immediately.
- **You must address all feedback** before your work is complete.

---

## Review Feedback

*[This section is empty initially.]*

---

## Objectives & Success Criteria

- All data models (Room, Track, PlaybackState, etc.) are defined as Pydantic models
- RoomManager service can create, retrieve, and remove rooms from in-memory storage
- Room IDs are short, shareable, and unique
- Empty rooms are cleaned up after all users disconnect
- REST endpoints `POST /api/rooms` and `GET /api/rooms/{room_id}` work correctly
- **Implementation command**: `spec-kitty implement WP02 --base WP01`

## Context & Constraints

- **Data model**: `kitty-specs/001-thumpin-mvp/data-model.md` — entity definitions and relationships
- **Contracts**: `kitty-specs/001-thumpin-mvp/contracts/api.md` — REST endpoint shapes
- **Storage**: In-memory only. A simple `dict[str, Room]` keyed by room_id. No persistence across restarts.
- **Concurrency**: Use asyncio locks for thread safety on room state mutations

## Subtasks & Detailed Guidance

### Subtask T007 – Create Pydantic models

- **Purpose**: Define all data structures used throughout the application.
- **Steps**:
  1. Create `backend/app/models/track.py`:
     ```python
     from pydantic import BaseModel
     from enum import Enum

     class Source(str, Enum):
         YOUTUBE = "youtube"
         SOUNDCLOUD = "soundcloud"

     class Track(BaseModel):
         id: str  # UUID generated on creation
         source: Source
         source_id: str
         title: str
         artist: str
         album: str = ""
         duration_ms: int
         thumbnail_url: str
         stream_url: str | None = None

     class TrackSearchResult(BaseModel):
         source: Source
         source_id: str
         title: str
         artist: str
         album: str = ""
         duration_ms: int
         thumbnail_url: str
         source_name: str  # "YouTube" or "SoundCloud"
         source_logo_url: str

     class StreamInfo(BaseModel):
         url: str
         format: str
         expires_at: str | None = None
     ```
  2. Create `backend/app/models/room.py`:
     ```python
     from pydantic import BaseModel
     from datetime import datetime

     class PlaybackState(BaseModel):
         is_playing: bool = False
         position_ms: int = 0
         last_sync_at: datetime = Field(default_factory=datetime.utcnow)

     class Room(BaseModel):
         room_id: str
         created_at: datetime = Field(default_factory=datetime.utcnow)
         current_track: Track | None = None
         playback: PlaybackState = Field(default_factory=PlaybackState)
         queue: list[Track] = Field(default_factory=list)
         connected_users: set[str] = Field(default_factory=set)

         class Config:
             arbitrary_types_allowed = True
     ```
  3. Create `backend/app/models/__init__.py` re-exporting all models.
- **Files**: `backend/app/models/track.py`, `backend/app/models/room.py`, `backend/app/models/__init__.py`
- **Parallel?**: No — prerequisite for T008-T011

### Subtask T008 – Implement RoomManager service

- **Purpose**: Central service managing all room state. Singleton pattern.
- **Steps**:
  1. Create `backend/app/services/room_manager.py`:
     - Class `RoomManager` with:
       - `_rooms: dict[str, Room]` — in-memory store
       - `_locks: dict[str, asyncio.Lock]` — per-room locks for concurrent access
       - `async create_room() -> Room` — generates ID, creates Room, stores it
       - `get_room(room_id: str) -> Room | None` — lookup by ID
       - `async remove_room(room_id: str) -> None` — delete room and its lock
       - `async add_user(room_id: str, user_id: str) -> None` — add to connected_users
       - `async remove_user(room_id: str, user_id: str) -> None` — remove from connected_users, trigger cleanup check
       - `get_room_lock(room_id: str) -> asyncio.Lock` — get or create lock for room
     - Instantiate as module-level singleton: `room_manager = RoomManager()`
  2. Use the logger from `logging_config.py` to log room creation, deletion, user join/leave events
- **Files**: `backend/app/services/room_manager.py`
- **Parallel?**: No — depends on T007

### Subtask T009 – Implement room ID generation

- **Purpose**: Generate short, human-friendly, unique room IDs.
- **Steps**:
  1. In `room_manager.py` or a utility module, implement ID generation:
     - 6 characters, uppercase alphanumeric (A-Z, 0-9), excluding ambiguous chars (O, 0, I, 1, L)
     - Check for uniqueness against existing rooms
     - Retry up to 10 times on collision (extremely unlikely with 30^6 = 729M combinations)
  2. Example: `"A3KF9X"`, `"BMRT7W"`
- **Files**: `backend/app/services/room_manager.py` (or `backend/app/utils.py`)
- **Parallel?**: Yes — after T008 skeleton exists
- **Notes**: Keep IDs short for easy sharing/typing

### Subtask T010 – Implement room cleanup logic

- **Purpose**: Remove rooms when all users have disconnected to prevent memory leaks.
- **Steps**:
  1. In `RoomManager.remove_user()`, after removing the user:
     - If `len(room.connected_users) == 0`, schedule cleanup
     - Use a short grace period (e.g., 30 seconds) via `asyncio.create_task` with `asyncio.sleep` before actual deletion
     - If a user reconnects during grace period, cancel cleanup
  2. Log room cleanup events
- **Files**: `backend/app/services/room_manager.py`
- **Parallel?**: Yes — after T008 skeleton exists
- **Notes**: Grace period prevents premature cleanup during brief disconnects

### Subtask T011 – Create room REST endpoints

- **Purpose**: HTTP endpoints for room creation and existence checks.
- **Steps**:
  1. Create `backend/app/api/routes.py`:
     ```python
     from fastapi import APIRouter, HTTPException

     router = APIRouter(prefix="/api")

     @router.post("/rooms")
     async def create_room():
         room = await room_manager.create_room()
         return {"room_id": room.room_id, "created_at": room.created_at.isoformat()}

     @router.get("/rooms/{room_id}")
     async def get_room(room_id: str):
         room = room_manager.get_room(room_id.upper())
         if not room:
             raise HTTPException(status_code=404, detail="Room not found")
         return {
             "room_id": room.room_id,
             "user_count": len(room.connected_users),
             "current_track": room.current_track.model_dump() if room.current_track else None
         }
     ```
  2. Register the router in `main.py`: `app.include_router(router)`
  3. Log API requests
- **Files**: `backend/app/api/routes.py`, update `backend/app/main.py`
- **Parallel?**: No — depends on T008

## Risks & Mitigations

- **Concurrent access**: Multiple WebSocket handlers may mutate the same room simultaneously. Per-room asyncio locks prevent race conditions.
- **Memory leaks**: Room cleanup with grace period ensures abandoned rooms don't accumulate. Log room count periodically.
- **Room ID collisions**: Extremely unlikely with 6-char IDs, but uniqueness check + retry handles it.

## Review Guidance

- Verify `POST /api/rooms` returns a valid room ID and 201 status
- Verify `GET /api/rooms/{valid_id}` returns room info
- Verify `GET /api/rooms/{invalid_id}` returns 404
- Verify models validate correctly (Pydantic validation)
- Verify room cleanup triggers when last user disconnects (can test via unit test)

## Activity Log

- 2026-03-27T02:41:36Z – system – lane=planned – Prompt created.
- 2026-03-27T03:36:05Z – claude-opus-4-6 – shell_pid=65968 – lane=doing – Assigned agent via workflow command
- 2026-03-27T03:37:47Z – claude-opus-4-6 – shell_pid=65968 – lane=for_review – Ready for review: Pydantic models, RoomManager with asyncio locks + cleanup, room ID generation, POST/GET /api/rooms endpoints
- 2026-03-27T03:40:00Z – claude-opus-4-6 – shell_pid=67808 – lane=doing – Started review via workflow command
- 2026-03-27T03:40:52Z – claude-opus-4-6 – shell_pid=67808 – lane=done – Review passed: models, RoomManager, and REST endpoints all correct. Fixed unused imports (string, datetime, timezone, Track) in room_manager.py during review.
