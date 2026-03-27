# Data Model: Thumpin' MVP

**Date**: 2026-03-27
**Storage**: In-memory (Python dataclasses/Pydantic models)

## Entities

### Room

Represents a listening session.

| Field | Type | Description |
|-------|------|-------------|
| room_id | string | Unique identifier, generated on creation |
| created_at | datetime | When the room was created |
| current_track | Track \| null | Currently-playing track (null if nothing playing) |
| playback_state | PlaybackState | Current playback status |
| queue | list[Track] | Ordered list of upcoming tracks |
| connected_users | set[string] | Set of WebSocket connection IDs |

### Track

A piece of music from a connector.

| Field | Type | Description |
|-------|------|-------------|
| id | string | Unique ID (generated, not source ID) |
| source | enum(youtube, soundcloud) | Which connector this track came from |
| source_id | string | ID on the source platform |
| title | string | Track title |
| artist | string | Artist name |
| album | string | Album title (may be empty) |
| duration_ms | int | Track duration in milliseconds |
| thumbnail_url | string | URL to album art / thumbnail |
| stream_url | string \| null | Direct audio stream URL (extracted on demand) |

### PlaybackState

Current playback status for a room.

| Field | Type | Description |
|-------|------|-------------|
| is_playing | bool | Whether audio is currently playing |
| position_ms | int | Current playback position in milliseconds |
| last_sync_at | datetime | Timestamp of last position sync (for calculating drift) |

### TrackSearchResult

Result from a connector search (subset of Track, no stream URL).

| Field | Type | Description |
|-------|------|-------------|
| source | enum(youtube, soundcloud) | Connector source |
| source_id | string | ID on the source platform |
| title | string | Track title |
| artist | string | Artist name |
| album | string | Album title |
| duration_ms | int | Track duration |
| thumbnail_url | string | Thumbnail URL |
| source_name | string | Display name ("YouTube", "SoundCloud") |
| source_logo_url | string | Logo URL for the source |

### StreamInfo

Extracted stream information from yt-dlp.

| Field | Type | Description |
|-------|------|-------------|
| url | string | Direct audio stream URL |
| format | string | Audio format (e.g., "opus", "mp3") |
| expires_at | datetime \| null | When the URL expires (if applicable) |

## Relationships

- A **Room** has zero or one **current Track** and an ordered list of queued **Tracks**
- A **Room** has zero or more connected users (by connection ID)
- A **Track** belongs to one **Room** (tracks are room-scoped, not global)
- **TrackSearchResult** is a transient object returned from connector search — not stored in room state
- **StreamInfo** is extracted on-demand from a Track's source_id via the connector

## State Transitions

### Room Lifecycle
```
Created → Active (users connected, tracks playing) → Empty (all users disconnected) → Cleaned up
```

### Track Lifecycle in Queue
```
Search Result → Added to Queue → Playing (moved from queue to current_track) → Finished → Removed
```

### Playback State
```
Stopped (no track) → Playing → Paused → Playing → ... → Stopped (queue empty)
```
