---
work_package_id: WP04
title: WebSocket & Playback Sync Engine
lane: "done"
dependencies:
- WP02
base_branch: 001-thumpin-mvp-WP02
base_commit: f307bc0e4ba0175e70c9b0e4e973b8baad0ba636
created_at: '2026-03-27T03:51:35.965422+00:00'
subtasks:
- T017
- T018
- T019
- T020
- T021
- T022
phase: Phase 1 - Foundation
assignee: ''
agent: "claude-reviewer"
shell_pid: "74733"
review_status: "approved"
reviewed_by: "Harjun751"
history:
- timestamp: '2026-03-27T02:41:36Z'
  lane: planned
  agent: system
  shell_pid: ''
  action: Prompt generated via /spec-kitty.tasks
requirement_refs:
- FR-003
- FR-005
- FR-006
- FR-007
- FR-008
- FR-009
- FR-010
- FR-011
- FR-012
- FR-014
- FR-015
- FR-016
---

# Work Package Prompt: WP04 – WebSocket & Playback Sync Engine

## ⚠️ IMPORTANT: Review Feedback Status

**Read this first if you are implementing this task!**

- **Has review feedback?**: Check the `review_status` field above. If it says `has_feedback`, scroll to the **Review Feedback** section immediately.

---

## Review Feedback

*[This section is empty initially.]*

---

## Objectives & Success Criteria

- WebSocket endpoint at `/ws/{room_id}` handles client connections per room
- Clients receive full room state on connect (including mid-track sync position)
- All playback commands (pause, resume, skip) broadcast to all room members
- Queue operations (add, remove, reorder) update state and broadcast to all members
- Pre-caching extracts the next track's stream URL proactively
- Track failures notify all users and auto-advance to next track
- **Implementation command**: `spec-kitty implement WP04 --base WP03`

## Context & Constraints

- **Contracts**: `kitty-specs/001-thumpin-mvp/contracts/api.md` — full WebSocket message protocol
- **Data model**: Room, Track, PlaybackState from `kitty-specs/001-thumpin-mvp/data-model.md`
- **Research**: R2 (client-side streaming), R3 (WebSocket sync), R6 (pre-caching)
- **Dependencies**: RoomManager from WP02, ConnectorRegistry from WP03
- **Concurrency**: Use per-room asyncio locks from RoomManager for all state mutations

## Subtasks & Detailed Guidance

### Subtask T017 – WebSocket connection handler

- **Purpose**: Manage WebSocket lifecycle — connect users to rooms, track connections, handle disconnects.
- **Steps**:
  1. Create `backend/app/api/websocket.py`:
     ```python
     from fastapi import WebSocket, WebSocketDisconnect
     import uuid

     class ConnectionManager:
         def __init__(self):
             self._connections: dict[str, dict[str, WebSocket]] = {}
             # room_id -> { user_id -> WebSocket }

         async def connect(self, room_id: str, websocket: WebSocket) -> str:
             await websocket.accept()
             user_id = str(uuid.uuid4())
             if room_id not in self._connections:
                 self._connections[room_id] = {}
             self._connections[room_id][user_id] = websocket
             await room_manager.add_user(room_id, user_id)
             return user_id

         async def disconnect(self, room_id: str, user_id: str):
             if room_id in self._connections:
                 self._connections[room_id].pop(user_id, None)
                 if not self._connections[room_id]:
                     del self._connections[room_id]
             await room_manager.remove_user(room_id, user_id)

         async def broadcast(self, room_id: str, message: dict, exclude: str | None = None):
             if room_id not in self._connections:
                 return
             for uid, ws in list(self._connections[room_id].items()):
                 if uid == exclude:
                     continue
                 try:
                     await ws.send_json(message)
                 except Exception:
                     pass  # Handle stale connections

         async def send_to(self, room_id: str, user_id: str, message: dict):
             ws = self._connections.get(room_id, {}).get(user_id)
             if ws:
                 await ws.send_json(message)
     ```
  2. Add WebSocket route in `main.py` or `websocket.py`:
     ```python
     @app.websocket("/ws/{room_id}")
     async def websocket_endpoint(websocket: WebSocket, room_id: str):
         room = room_manager.get_room(room_id.upper())
         if not room:
             await websocket.close(code=4004, reason="Room not found")
             return
         user_id = await connection_manager.connect(room_id.upper(), websocket)
         try:
             # Send initial room state
             await send_room_state(room_id.upper(), user_id)
             # Message loop
             while True:
                 data = await websocket.receive_json()
                 await handle_client_message(room_id.upper(), user_id, data)
         except WebSocketDisconnect:
             await connection_manager.disconnect(room_id.upper(), user_id)
     ```
  3. Log connection/disconnection events with room_id and user count
- **Files**: `backend/app/api/websocket.py`, update `backend/app/main.py`
- **Parallel?**: No — prerequisite for T018-T022

### Subtask T018 – Client→server message parsing and dispatch

- **Purpose**: Parse incoming WebSocket messages and dispatch to appropriate handlers.
- **Steps**:
  1. Create message handler function in `websocket.py`:
     ```python
     async def handle_client_message(room_id: str, user_id: str, data: dict):
         msg_type = data.get("type")
         async with room_manager.get_room_lock(room_id):
             room = room_manager.get_room(room_id)
             if not room:
                 return

             if msg_type == "pause":
                 await handle_pause(room_id, room)
             elif msg_type == "resume":
                 await handle_resume(room_id, room)
             elif msg_type == "skip":
                 await handle_skip(room_id, room)
             elif msg_type == "queue_add":
                 await handle_queue_add(room_id, room, data)
             elif msg_type == "queue_remove":
                 await handle_queue_remove(room_id, room, data)
             elif msg_type == "queue_reorder":
                 await handle_queue_reorder(room_id, room, data)
             elif msg_type == "track_ended":
                 await handle_track_ended(room_id, room)
             else:
                 logger.warning(f"Unknown message type: {msg_type}")
     ```
  2. Implement each handler:
     - **pause**: Set `room.playback.is_playing = False`, calculate and freeze `position_ms`, broadcast `playback_command` with action `pause`
     - **resume**: Set `room.playback.is_playing = True`, update `last_sync_at`, broadcast `playback_command` with action `resume`
     - **skip**: Advance to next track (same as track_ended)
     - **queue_add**: Create Track from data (generate UUID for `id`), append to `room.queue`, broadcast `queue_updated`. If no current track, auto-start playing the added track.
     - **queue_remove**: Find track by `track_id` in queue, remove it, broadcast `queue_updated`
     - **queue_reorder**: Move track from current index to `new_index`, broadcast `queue_updated`
     - **track_ended**: Advance to next track (see T019)
  3. Log each message type with room_id
- **Files**: `backend/app/api/websocket.py`
- **Parallel?**: No — builds on T017

### Subtask T019 – Server→client broadcasting

- **Purpose**: Send state updates to all clients in a room.
- **Steps**:
  1. Implement `send_room_state()` — sends full state to a specific user (used on join):
     ```python
     async def send_room_state(room_id: str, user_id: str):
         room = room_manager.get_room(room_id)
         if not room:
             return
         current_position = calculate_current_position(room)
         state = {
             "type": "room_state",
             "room_id": room_id,
             "current_track": room.current_track.model_dump() if room.current_track else None,
             "playback": {
                 "is_playing": room.playback.is_playing,
                 "position_ms": current_position,
             },
             "queue": [t.model_dump(exclude={"stream_url"}) for t in room.queue],
         }
         # Include stream_url in current_track for joining user
         await connection_manager.send_to(room_id, user_id, state)
     ```
  2. Implement `broadcast_playback_command()`:
     ```python
     async def broadcast_playback_command(room_id: str, action: str, position_ms: int):
         await connection_manager.broadcast(room_id, {
             "type": "playback_command",
             "action": action,
             "position_ms": position_ms,
         })
     ```
  3. Implement `broadcast_track_changed()` — sends new track with stream URL to all clients
  4. Implement `broadcast_queue_updated()` — sends full queue (without stream URLs) to all clients
  5. Implement `broadcast_error()` — sends error message to all clients
  6. Implement track advancement logic (used by skip and track_ended):
     - If queue is non-empty: pop queue[0], set as current_track, extract stream URL, broadcast `track_changed`, trigger pre-cache for new queue[0]
     - If queue is empty: set current_track to None, broadcast `track_changed` with null track
- **Files**: `backend/app/api/websocket.py`
- **Parallel?**: No — builds on T018

### Subtask T020 – Playback sync logic

- **Purpose**: Accurately track and sync playback position across users, especially for mid-track joins.
- **Steps**:
  1. Implement `calculate_current_position(room: Room) -> int`:
     ```python
     def calculate_current_position(room: Room) -> int:
         if not room.playback.is_playing:
             return room.playback.position_ms
         elapsed = (datetime.utcnow() - room.playback.last_sync_at).total_seconds() * 1000
         current = room.playback.position_ms + int(elapsed)
         if room.current_track:
             return min(current, room.current_track.duration_ms)
         return current
     ```
  2. Update position on pause: freeze `position_ms` to calculated current position
  3. Update position on resume: set `position_ms` to current, update `last_sync_at` to now
  4. On track change: reset `position_ms` to 0, set `last_sync_at` to now
  5. Mid-track join: `send_room_state` uses `calculate_current_position` so new users get the exact current position
- **Files**: `backend/app/api/websocket.py` or `backend/app/services/playback.py`
- **Parallel?**: No — tightly coupled with T018/T019

### Subtask T021 – Pre-caching logic

- **Purpose**: Extract the next track's stream URL before the current track ends, enabling sub-1s transitions.
- **Steps**:
  1. When a track starts playing (either from queue_add auto-start or track advancement):
     - Check if `room.queue` has items
     - If yes, kick off async extraction of `queue[0]`'s stream URL via the appropriate connector
     - Store the extracted stream_url on the Track object in the queue
     - Send `prefetch` message to all clients:
       ```python
       await connection_manager.broadcast(room_id, {
           "type": "prefetch",
           "track": {
               "id": track.id,
               "stream_url": stream_info.url,
           }
       })
       ```
  2. Use `asyncio.create_task()` for background extraction — don't block the message handler
  3. Handle extraction failure: log error, clients will fall back to on-demand extraction
- **Files**: `backend/app/api/websocket.py`
- **Parallel?**: Yes — can develop after T019 core is working
- **Notes**: Pre-cache is best-effort. If it fails, the track transition will be slightly slower but still work.

### Subtask T022 – Track failure handling

- **Purpose**: When a track fails to load or play, notify users and auto-advance. No silent failures (FR-016).
- **Steps**:
  1. In stream URL extraction (both on-demand and pre-cache):
     - Catch yt-dlp exceptions (network errors, video unavailable, etc.)
     - Broadcast error to all room members:
       ```python
       await connection_manager.broadcast(room_id, {
           "type": "error",
           "message": f"Failed to load track: {track.title} - {str(error)}",
           "track_id": track.id,
       })
       ```
     - Auto-advance to next track in queue
     - Log the failure with full error details
  2. Handle edge case: if next track also fails, keep advancing (but cap at 3 consecutive failures to prevent infinite loop)
  3. If all tracks fail, stop playback and send appropriate error
- **Files**: `backend/app/api/websocket.py`
- **Parallel?**: Yes — can develop after T019 core is working

## Risks & Mitigations

- **Race conditions**: All queue/playback mutations are wrapped in per-room asyncio locks
- **WebSocket connection drops**: ConnectionManager handles stale connections gracefully in broadcast
- **yt-dlp stream URL expiry**: YouTube URLs expire after hours. For MVP, re-extract if playback reports failure. Track this in logs.
- **Drift between clients**: Small drift (50-100ms) is acceptable for music. If problematic, periodic sync pulses can be added later.
- **Pre-cache task leaks**: Use proper task tracking to cancel pre-cache tasks when room is cleaned up

## Review Guidance

- Test with two WebSocket clients (can use `websocat` or a simple Python script):
  1. Both connect to same room
  2. One sends `queue_add`, both receive `queue_updated`
  3. Track auto-starts if first in queue
  4. One sends `pause`, both receive `playback_command` with `pause`
  5. One sends `resume`, both receive `playback_command` with `resume`
  6. One sends `skip`, both receive `track_changed`
- Verify mid-track join: connect client after track has been playing for 30s, verify `room_state` has correct `position_ms`
- Verify error handling: try to play an invalid track, verify error message is broadcast

## Activity Log

- 2026-03-27T02:41:36Z – system – lane=planned – Prompt created.
- 2026-03-27T03:51:36Z – claude-wp04 – shell_pid=71471 – lane=doing – Assigned agent via workflow command
- 2026-03-27T03:58:49Z – claude-wp04 – shell_pid=71471 – lane=for_review – Ready for review: WebSocket endpoint, ConnectionManager, message dispatch, playback sync, pre-caching, error handling. Connector stubs included for branch self-containment.
- 2026-03-27T04:02:26Z – claude-reviewer – shell_pid=74733 – lane=doing – Started review via workflow command
- 2026-03-27T04:04:03Z – claude-reviewer – shell_pid=74733 – lane=done – Review passed: ConnectionManager, websocket_endpoint with room guard and disconnect handling, full message dispatch, calculate_current_position for mid-track join, _precache_track background task correctly scheduled after lock release, consecutive failure cap at 3. Connector stubs match WP03 interface — clean merge expected.
