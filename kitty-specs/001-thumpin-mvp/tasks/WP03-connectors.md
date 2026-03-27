---
work_package_id: WP03
title: Connector Interface & Implementations
lane: "done"
dependencies: [WP01]
base_branch: 001-thumpin-mvp-WP01
base_commit: 737bbd815490ac6aa08abd61f1cf3347a1fa2083
created_at: '2026-03-27T03:44:11.144474+00:00'
subtasks:
- T012
- T013
- T014
- T015
- T016
phase: Phase 1 - Foundation
assignee: ''
agent: "claude-opus-4-6"
shell_pid: "70698"
review_status: "approved"
reviewed_by: "Harjun751"
history:
- timestamp: '2026-03-27T02:41:36Z'
  lane: planned
  agent: system
  shell_pid: ''
  action: Prompt generated via /spec-kitty.tasks
requirement_refs:
- FR-004
- FR-012
---

# Work Package Prompt: WP03 – Connector Interface & Implementations

## ⚠️ IMPORTANT: Review Feedback Status

**Read this first if you are implementing this task!**

- **Has review feedback?**: Check the `review_status` field above. If it says `has_feedback`, scroll to the **Review Feedback** section immediately.

---

## Review Feedback

*[This section is empty initially.]*

---

## Objectives & Success Criteria

- Abstract `BaseConnector` class defines the contract for all music source integrations
- YouTube connector searches and extracts audio stream URLs using yt-dlp
- SoundCloud connector searches and extracts audio stream URLs using yt-dlp
- ConnectorRegistry aggregates results from all connectors in parallel
- `GET /api/search?q={query}` returns combined results from YouTube and SoundCloud
- **Implementation command**: `spec-kitty implement WP03 --base WP01`

## Context & Constraints

- **Architecture spec**: Each connector in its own folder: `connectors/youtube/`, `connectors/soundcloud/`
- **Research**: `kitty-specs/001-thumpin-mvp/research.md` — R5 (connector design), R7 (yt-dlp usage)
- **Data model**: `TrackSearchResult` and `StreamInfo` from `kitty-specs/001-thumpin-mvp/data-model.md`
- **Contracts**: Search endpoint shape in `kitty-specs/001-thumpin-mvp/contracts/api.md`
- **yt-dlp**: Use as Python library (`import yt_dlp`), not CLI subprocess

## Subtasks & Detailed Guidance

### Subtask T012 – Create BaseConnector abstract class

- **Purpose**: Define the interface that all connectors must implement.
- **Steps**:
  1. Create `backend/app/connectors/base.py`:
     ```python
     from abc import ABC, abstractmethod
     from app.models.track import TrackSearchResult, StreamInfo

     class BaseConnector(ABC):
         @property
         @abstractmethod
         def source_name(self) -> str:
             """Display name, e.g., 'YouTube'"""
             ...

         @property
         @abstractmethod
         def source_logo_url(self) -> str:
             """Path to source logo, e.g., '/assets/youtube-logo.svg'"""
             ...

         @abstractmethod
         async def search(self, query: str, limit: int = 10) -> list[TrackSearchResult]:
             """Search for tracks matching the query."""
             ...

         @abstractmethod
         async def get_stream_url(self, source_id: str) -> StreamInfo:
             """Extract the direct audio stream URL for a track."""
             ...
     ```
  2. Create `backend/app/connectors/__init__.py`
- **Files**: `backend/app/connectors/base.py`, `backend/app/connectors/__init__.py`
- **Parallel?**: No — prerequisite for T013, T014

### Subtask T013 – Implement YouTube connector

- **Purpose**: Search YouTube and extract audio URLs using yt-dlp.
- **Steps**:
  1. Create `backend/app/connectors/youtube/__init__.py`
  2. Create `backend/app/connectors/youtube/connector.py`:
     ```python
     import yt_dlp
     import asyncio
     from functools import partial

     class YouTubeConnector(BaseConnector):
         source_name = "YouTube"
         source_logo_url = "/assets/youtube-logo.svg"

         async def search(self, query: str, limit: int = 10) -> list[TrackSearchResult]:
             ydl_opts = {
                 'extract_flat': True,
                 'quiet': True,
                 'no_warnings': True,
             }
             search_url = f"ytsearch{limit}:{query}"
             # Run yt-dlp in executor to avoid blocking event loop
             loop = asyncio.get_event_loop()
             with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                 info = await loop.run_in_executor(
                     None, partial(ydl.extract_info, search_url, download=False)
                 )
             results = []
             for entry in info.get('entries', []):
                 results.append(TrackSearchResult(
                     source=Source.YOUTUBE,
                     source_id=entry.get('id', ''),
                     title=entry.get('title', 'Unknown'),
                     artist=entry.get('uploader', entry.get('channel', 'Unknown')),
                     album='',  # YouTube doesn't have albums
                     duration_ms=int(entry.get('duration', 0)) * 1000,
                     thumbnail_url=entry.get('thumbnail', ''),
                     source_name=self.source_name,
                     source_logo_url=self.source_logo_url,
                 ))
             return results

         async def get_stream_url(self, source_id: str) -> StreamInfo:
             ydl_opts = {
                 'format': 'bestaudio',
                 'quiet': True,
                 'no_warnings': True,
             }
             url = f"https://www.youtube.com/watch?v={source_id}"
             loop = asyncio.get_event_loop()
             with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                 info = await loop.run_in_executor(
                     None, partial(ydl.extract_info, url, download=False)
                 )
             return StreamInfo(
                 url=info['url'],
                 format=info.get('ext', 'unknown'),
                 expires_at=None,
             )
     ```
  3. Log search queries and result counts, log stream URL extraction
  4. Add timeout handling: wrap yt-dlp calls with `asyncio.wait_for(coro, timeout=10.0)`
- **Files**: `backend/app/connectors/youtube/__init__.py`, `backend/app/connectors/youtube/connector.py`
- **Parallel?**: No — depends on T012; but T014 can proceed in parallel with this
- **Notes**: yt-dlp extraction is CPU-bound; `run_in_executor` prevents blocking the async event loop. The `artist` field maps to YouTube's `uploader` or `channel` field.

### Subtask T014 – Implement SoundCloud connector

- **Purpose**: Search SoundCloud and extract audio URLs using yt-dlp.
- **Steps**:
  1. Create `backend/app/connectors/soundcloud/__init__.py`
  2. Create `backend/app/connectors/soundcloud/connector.py`:
     - Same structure as YouTube connector
     - Search URL: `f"scsearch{limit}:{query}"`
     - Stream URL extraction: `f"https://soundcloud.com/{source_id}"` (note: SoundCloud source_id may be a URL path)
     - Map SoundCloud metadata fields:
       - `title` → track title
       - `uploader` → artist
       - `album` → may be empty or available
       - `duration` → convert to ms
       - `thumbnail` → album art
     - `source_name = "SoundCloud"`, `source_logo_url = "/assets/soundcloud-logo.svg"`
  3. Log search queries and result counts
  4. Add same timeout handling as YouTube
- **Files**: `backend/app/connectors/soundcloud/__init__.py`, `backend/app/connectors/soundcloud/connector.py`
- **Parallel?**: Yes — independent of T013
- **Notes**: SoundCloud's yt-dlp metadata may differ slightly from YouTube. Test with real queries to verify field mapping.

### Subtask T015 – Create ConnectorRegistry

- **Purpose**: Aggregate search results from all registered connectors, running searches in parallel.
- **Steps**:
  1. Create `backend/app/connectors/registry.py`:
     ```python
     import asyncio
     from app.connectors.base import BaseConnector

     class ConnectorRegistry:
         def __init__(self):
             self._connectors: list[BaseConnector] = []

         def register(self, connector: BaseConnector):
             self._connectors.append(connector)

         async def search_all(self, query: str, limit: int = 10) -> list[TrackSearchResult]:
             tasks = [c.search(query, limit) for c in self._connectors]
             results = await asyncio.gather(*tasks, return_exceptions=True)
             combined = []
             for result in results:
                 if isinstance(result, Exception):
                     logger.error(f"Connector search failed: {result}")
                     continue
                 combined.extend(result)
             return combined

         def get_connector_for_source(self, source: Source) -> BaseConnector | None:
             for c in self._connectors:
                 if c.source_name.lower() == source.value:
                     return c
             return None
     ```
  2. Initialize in `main.py` or a startup module:
     ```python
     registry = ConnectorRegistry()
     registry.register(YouTubeConnector())
     registry.register(SoundCloudConnector())
     ```
  3. Log registration and search aggregation
- **Files**: `backend/app/connectors/registry.py`, update `backend/app/main.py`
- **Parallel?**: No — depends on T013, T014

### Subtask T016 – Create search REST endpoint

- **Purpose**: Expose aggregated search as a REST endpoint.
- **Steps**:
  1. Add to `backend/app/api/routes.py`:
     ```python
     @router.get("/search")
     async def search_tracks(q: str, limit: int = 10):
         if not q.strip():
             raise HTTPException(status_code=400, detail="Search query cannot be empty")
         results = await registry.search_all(q.strip(), limit)
         return {"results": [r.model_dump() for r in results]}
     ```
  2. Log search queries and result counts
  3. Handle edge cases: empty query (400), no results (200 with empty list)
- **Files**: Update `backend/app/api/routes.py`
- **Parallel?**: No — depends on T015

## Risks & Mitigations

- **yt-dlp rate limiting**: YouTube may rate-limit rapid searches. Add exponential backoff retry logic.
- **Slow extraction**: yt-dlp can take 2-5s per search. Running in executor prevents blocking, but user still waits. Log timing for monitoring.
- **SoundCloud URL format**: SoundCloud source IDs may be URL paths rather than simple IDs. Store the full URL or path as `source_id`.
- **Network errors**: Wrap yt-dlp calls in try/except; return partial results if one connector fails.

## Review Guidance

- Verify `GET /api/search?q=test` returns results from both YouTube and SoundCloud
- Verify each result has all required fields (title, artist, source_name, source_logo_url, etc.)
- Verify error handling: empty query returns 400, one connector failure doesn't crash the whole search
- Verify stream URL extraction works for at least one YouTube and one SoundCloud track

## Activity Log

- 2026-03-27T02:41:36Z – system – lane=planned – Prompt created.
- 2026-03-27T03:44:11Z – claude-opus-4-6 – shell_pid=69072 – lane=doing – Assigned agent via workflow command
- 2026-03-27T03:48:30Z – claude-opus-4-6 – shell_pid=69072 – lane=for_review – Ready for review: BaseConnector, YouTube + SoundCloud via yt-dlp with async executor + timeouts, ConnectorRegistry with parallel gather + fault tolerance, GET /api/search endpoint
- 2026-03-27T03:49:33Z – claude-opus-4-6 – shell_pid=70698 – lane=doing – Started review via workflow command
- 2026-03-27T03:51:31Z – claude-opus-4-6 – shell_pid=70698 – lane=done – Review passed: BaseConnector ABC, YouTubeConnector and SoundCloudConnector with yt-dlp via run_in_executor and 15s timeouts, ConnectorRegistry with parallel gather and per-connector error isolation, GET /api/search endpoint, connector registration in lifespan. SoundCloud source_id correctly uses webpage_url for reliable re-extraction. Models included for self-containment.
