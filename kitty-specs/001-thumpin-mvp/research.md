# Research: Thumpin' MVP

**Date**: 2026-03-27
**Feature**: [spec.md](spec.md) | [plan.md](plan.md)

## R1: Backend Framework — FastAPI

**Decision**: Python 3.11+ with FastAPI
**Rationale**: Native yt-dlp integration (Python library), built-in async/await for WebSocket handling, lightweight and aligns with KISS principle. FastAPI's automatic OpenAPI docs aid development.
**Alternatives considered**:
- NestJS (TypeScript): Full-stack TypeScript, but yt-dlp integration requires CLI shelling
- Go (Fiber): Great concurrency, but yt-dlp integration is CLI-only
- Flask: Simpler but lacks native async/WebSocket support

## R2: Audio Streaming Strategy

**Decision**: Client-side streaming with server coordination
**Rationale**: yt-dlp extracts direct audio URLs from YouTube/SoundCloud. Clients load audio directly from the source in their browsers. Server sends sync commands (play, pause, seek-to-position) over WebSocket. This minimizes server bandwidth and latency — audio doesn't proxy through the server.
**Alternatives considered**:
- Server-proxied streaming: Tighter control but adds latency (extra network hop), scales poorly with users × bitrate

**Implementation approach**:
1. Backend uses yt-dlp to extract the best audio-only stream URL
2. URL is sent to all clients in the room via WebSocket
3. Each client creates an HTML5 `<audio>` element with the direct URL
4. Server sends timed commands: `{ type: "play", position_ms: 12345 }`, `{ type: "pause" }`
5. Clients obey commands, adjusting their local audio element

## R3: Real-Time Sync via WebSocket

**Decision**: Single WebSocket connection per user to their room
**Rationale**: WebSockets provide bidirectional, low-latency communication. FastAPI has built-in WebSocket support. Each client maintains one connection to the server for the duration of their room session.

**Message types** (server → client):
- `room_state`: Full state on join (current track, queue, playback position, playing/paused)
- `track_changed`: New track started playing (includes audio URL, metadata)
- `queue_updated`: Queue was modified (add, remove, reorder — sends full queue)
- `playback_command`: play/pause/skip with current position_ms
- `error`: Track failed to load, source unavailable, etc.

**Message types** (client → server):
- `pause`, `resume`, `skip`: Playback controls
- `queue_add`: Add track by search result ID
- `queue_remove`: Remove track by queue index
- `queue_reorder`: Move track from one position to another
- `search`: Search query (could also be REST)

## R4: State Management — In-Memory

**Decision**: In-memory Python data structures (dataclasses/Pydantic models in dicts)
**Rationale**: All MVP state is ephemeral. Rooms exist only while users are connected. No authentication, no saved data. A simple `dict[str, Room]` keyed by room ID is sufficient. Even 1000 rooms with 50 users each is negligible memory.
**Alternatives considered**:
- PostgreSQL: Overkill for ephemeral state, adds deployment complexity
- Redis: Useful for horizontal scaling later, unnecessary for single-server MVP

## R5: Connector Interface Design

**Decision**: Python abstract base class with per-connector implementations in separate folders
**Rationale**: Architecture spec mandates `connectors/youtube/`, `connectors/soundcloud/` folder structure. An abstract base class defines `search()` and `get_stream_url()` methods. Each connector implements these using yt-dlp with source-specific configuration.

**Interface shape**:
```python
class BaseConnector(ABC):
    @abstractmethod
    async def search(self, query: str, limit: int = 10) -> list[TrackSearchResult]: ...

    @abstractmethod
    async def get_stream_url(self, track_id: str) -> StreamInfo: ...
```

yt-dlp handles both YouTube and SoundCloud, but each connector wraps it with source-specific URL patterns and metadata extraction.

## R6: Pre-caching for Sub-1s Track Transitions

**Decision**: When a track starts playing, the server extracts the stream URL for the next track in queue and sends it to clients. Clients preload the audio.
**Rationale**: NFR requires ≤1s track transitions. yt-dlp URL extraction can take 1-3 seconds, so it must happen before the current track ends. Clients can use a second `<audio>` element to preload the next track's URL.

**Flow**:
1. Track N starts playing → server extracts URL for Track N+1
2. Server sends `prefetch` message with next track's audio URL
3. Client loads URL into a hidden `<audio>` element
4. When Track N ends → client swaps to preloaded audio, server confirms sync

## R7: yt-dlp Usage

**Decision**: Use yt-dlp as a Python library (not CLI)
**Rationale**: yt-dlp is importable as `yt_dlp` in Python. Using it as a library avoids subprocess overhead and provides structured data. Extract audio-only stream URLs with `format: 'bestaudio'`.

**Key options**:
- `extract_flat: True` for search results (metadata only, fast)
- `format: 'bestaudio'` for stream URL extraction
- YouTube search: `ytsearch10:{query}`
- SoundCloud search: `scsearch10:{query}`

## R8: Docker Deployment

**Decision**: Separate Dockerfiles for frontend and backend, orchestrated via docker-compose.yml
**Rationale**: Architecture spec mandates Docker containerization with individual Dockerfiles and compose orchestration. Frontend builds to static assets served by nginx. Backend runs uvicorn.

**Services**:
- `backend`: Python/FastAPI on uvicorn, exposes port 8000
- `frontend`: Vue built to static files, served by nginx on port 80, proxies `/api` and `/ws` to backend
