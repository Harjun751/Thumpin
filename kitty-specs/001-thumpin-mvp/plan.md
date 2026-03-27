# Implementation Plan: Thumpin' MVP

**Branch**: `001-thumpin-mvp` | **Date**: 2026-03-27 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/kitty-specs/001-thumpin-mvp/spec.md`

## Summary

Thumpin' is a self-hosted multi-user web application for collaborative music listening. Users create or join public rooms, search for tracks on YouTube and SoundCloud, build a shared queue, and listen in real-time sync. The MVP uses a Vue frontend, Python/FastAPI backend with WebSocket coordination, yt-dlp for connector integration, and in-memory state. Audio streams directly from source to client browsers; the server acts as a sync coordinator.

## Technical Context

**Language/Version**: Python 3.11+, TypeScript/JavaScript (Vue 3)
**Primary Dependencies**: FastAPI (backend), Vue 3 (frontend), yt-dlp (connectors), uvicorn (ASGI server)
**Storage**: In-memory (no database for MVP — rooms, queues, playback state are ephemeral)
**Testing**: pytest (backend), Vitest (frontend)
**Target Platform**: Self-hosted Docker deployment (Linux server)
**Project Type**: Web application (monorepo with backend + frontend)
**Performance Goals**: Track transitions ≤1s, WebSocket sync commands delivered within 100ms, search results returned within 3s
**Constraints**: Max ~50 users per room, no authentication, no persistent state across server restarts
**Scale/Scope**: Single server deployment, ephemeral rooms, YouTube + SoundCloud connectors only

## Constitution Check

*Constitution was skipped — no formal constitution defined. Proceeding with standard practices.*

## Project Structure

### Documentation (this feature)

```
kitty-specs/001-thumpin-mvp/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── contracts/           # Phase 1 output (WebSocket + REST API)
└── tasks.md             # Phase 2 output (/spec-kitty.tasks)
```

### Source Code (repository root)

```
backend/
├── app/
│   ├── main.py              # FastAPI app entry, CORS, lifespan
│   ├── models/              # Pydantic models (Room, Track, Queue, etc.)
│   ├── services/            # Business logic (room manager, playback sync)
│   ├── connectors/
│   │   ├── base.py          # Connector interface (abstract class)
│   │   ├── youtube/         # YouTube connector (yt-dlp)
│   │   └── soundcloud/      # SoundCloud connector (yt-dlp)
│   ├── api/
│   │   ├── routes.py        # REST endpoints (create room, search)
│   │   └── websocket.py     # WebSocket handler (room sync)
│   └── logging_config.py    # Logger setup (console + file)
├── requirements.txt
├── Dockerfile
└── tests/

frontend/
├── src/
│   ├── App.vue
│   ├── main.ts
│   ├── router/              # Vue Router (welcome, room)
│   ├── components/          # UI components matching Figma designs
│   │   ├── AlbumArtDisplay.vue
│   │   ├── Header.vue
│   │   ├── NowPlayingControls.vue
│   │   ├── ProgressBar.vue
│   │   ├── SearchBar.vue
│   │   ├── TabPanel.vue
│   │   ├── TrackInfo.vue
│   │   ├── TrackInfoCompact.vue
│   │   ├── TrackInfoQueueVariant.vue
│   │   ├── TrackInfoSearchVariant.vue
│   │   └── LogoAndText.vue
│   ├── pages/
│   │   ├── WelcomePage.vue
│   │   └── MusicRoom.vue
│   ├── composables/         # Vue composables (useWebSocket, useAudio, useRoom)
│   └── services/            # API client, WebSocket client
├── package.json
├── vite.config.ts
├── Dockerfile
└── tests/

docker-compose.yml           # Orchestrates frontend + backend
```

**Structure Decision**: Web application monorepo with separate `backend/` and `frontend/` directories, each with its own Dockerfile. Docker Compose orchestrates both services. Connectors live under `backend/app/connectors/` with each connector in its own subfolder per architecture spec.

## Complexity Tracking

*No constitution violations — section skipped.*
