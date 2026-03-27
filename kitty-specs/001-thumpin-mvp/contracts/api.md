# API Contracts: Thumpin' MVP

## REST Endpoints

### POST /api/rooms
Create a new public room.

**Request**: Empty body
**Response** (201):
```json
{
  "room_id": "abc123",
  "created_at": "2026-03-27T12:00:00Z"
}
```

### GET /api/rooms/{room_id}
Check if a room exists (used before WebSocket connection).

**Response** (200):
```json
{
  "room_id": "abc123",
  "user_count": 3,
  "current_track": { "title": "...", "artist": "...", "album": "..." } | null
}
```

**Response** (404):
```json
{ "detail": "Room not found" }
```

### GET /api/search?q={query}
Search for tracks across all connectors.

**Query Parameters**:
- `q` (required): Search term
- `limit` (optional, default 10): Max results per connector

**Response** (200):
```json
{
  "results": [
    {
      "source": "youtube",
      "source_id": "dQw4w9WgXcQ",
      "title": "Track Title",
      "artist": "Artist Name",
      "album": "Album Name",
      "duration_ms": 213000,
      "thumbnail_url": "https://...",
      "source_name": "YouTube",
      "source_logo_url": "/assets/youtube-logo.svg"
    }
  ]
}
```

## WebSocket Protocol

### Connection
```
ws://{host}/ws/{room_id}
```

Client connects to join a room. Server sends `room_state` immediately on connection.

### Server → Client Messages

**room_state** (sent on join):
```json
{
  "type": "room_state",
  "room_id": "abc123",
  "current_track": {
    "id": "track-uuid",
    "title": "...",
    "artist": "...",
    "album": "...",
    "duration_ms": 213000,
    "thumbnail_url": "...",
    "stream_url": "https://direct-audio-url..."
  } | null,
  "playback": {
    "is_playing": true,
    "position_ms": 45000
  },
  "queue": [
    {
      "id": "track-uuid-2",
      "title": "...",
      "artist": "...",
      "album": "...",
      "duration_ms": 180000,
      "thumbnail_url": "..."
    }
  ]
}
```

**playback_command**:
```json
{ "type": "playback_command", "action": "pause", "position_ms": 45000 }
{ "type": "playback_command", "action": "resume", "position_ms": 45000 }
```

**track_changed**:
```json
{
  "type": "track_changed",
  "track": {
    "id": "track-uuid",
    "title": "...",
    "artist": "...",
    "album": "...",
    "duration_ms": 213000,
    "thumbnail_url": "...",
    "stream_url": "https://direct-audio-url..."
  },
  "position_ms": 0
}
```

**queue_updated**:
```json
{
  "type": "queue_updated",
  "queue": [ /* full queue array */ ]
}
```

**prefetch**:
```json
{
  "type": "prefetch",
  "track": {
    "id": "track-uuid",
    "stream_url": "https://direct-audio-url..."
  }
}
```

**error**:
```json
{
  "type": "error",
  "message": "Track failed to load: source unavailable",
  "track_id": "track-uuid"
}
```

### Client → Server Messages

**pause**:
```json
{ "type": "pause" }
```

**resume**:
```json
{ "type": "resume" }
```

**skip**:
```json
{ "type": "skip" }
```

**queue_add**:
```json
{
  "type": "queue_add",
  "source": "youtube",
  "source_id": "dQw4w9WgXcQ",
  "title": "Track Title",
  "artist": "Artist Name",
  "album": "Album Name",
  "duration_ms": 213000,
  "thumbnail_url": "https://..."
}
```

**queue_remove**:
```json
{
  "type": "queue_remove",
  "track_id": "track-uuid"
}
```

**queue_reorder**:
```json
{
  "type": "queue_reorder",
  "track_id": "track-uuid",
  "new_index": 2
}
```

**track_ended**:
```json
{ "type": "track_ended" }
```
