---
work_package_id: WP06
title: Frontend — Room Layout, Album Art & Now Playing Controls
lane: "done"
dependencies:
- WP04
base_branch: 001-thumpin-mvp-WP04
base_commit: adfda23e78aaa7f6902c5f76e6f922fbf35c154b
created_at: '2026-03-27T04:04:48.024519+00:00'
subtasks:
- T030
- T031
- T032
- T033
- T034
- T035
- T036
phase: Phase 2 - User Stories
assignee: ''
agent: "claude"
shell_pid: "82936"
review_status: "has_feedback"
reviewed_by: "Harjun751"
review_feedback_file: "/tmp/spec-kitty-review-feedback-WP06.md"
history:
- timestamp: '2026-03-27T02:41:36Z'
  lane: planned
  agent: system
  shell_pid: ''
  action: Prompt generated via /spec-kitty.tasks
requirement_refs:
- FR-003
- FR-013
- FR-014
- FR-015
- FR-019
---

# Work Package Prompt: WP06 – Frontend — Room Layout, Album Art & Now Playing Controls

## ⚠️ IMPORTANT: Review Feedback Status

**Read this first if you are implementing this task!**

- **Has review feedback?**: Check the `review_status` field above. If it says `has_feedback`, scroll to the **Review Feedback** section immediately.

---

## Review Feedback

**Reviewed by**: Harjun751
**Status**: ❌ Changes Requested
**Date**: 2026-03-27
**Feedback file**: `/tmp/spec-kitty-review-feedback-WP06.md`

## Review Feedback for WP06

### Bug: Prefetched audio element loses `ended` listener on swap

**File**: `frontend/src/composables/useAudio.ts`

**Problem**: When `loadTrack()` swaps in a prefetched `Audio` element, the new `audioEl` was created by `prefetch()` via `new Audio()` — without the `ended` event listener. After the swap, when the track finishes playing, `onEnded()` (which calls `ws.sendTrackEnded()`) is never called. This breaks queue auto-advance for every track that follows a prefetched one.

**Reproduction path**:
1. Room has Track A playing
2. Server sends `prefetch` for Track B → `prefetchEl` created via `new Audio()` (no ended listener)
3. Track A's `audioEl` (has ended listener) fires → `sendTrackEnded()` → server moves to Track B
4. `track_changed` arrives → `loadTrack(streamB)` swaps `prefetchEl` in as new `audioEl`
5. Track B plays to completion — no `ended` event reaches `onEnded()` → queue stalls permanently

**Fix**: Add the ended listener to the prefetch element, or re-attach it after the swap. Simplest fix is to call `_createAudio()` logic when creating prefetch elements, e.g.:

```typescript
function prefetch(streamUrl: string) {
  if (prefetchEl) {
    prefetchEl.src = ''
  }
  prefetchEl = _createAudio()  // Use _createAudio() instead of new Audio()
  prefetchEl.preload = 'auto'
  prefetchEl.src = streamUrl
  console.log('[Audio] Pre-fetching next track')
}
```

This ensures the ended listener is always present regardless of which element becomes `audioEl`.

---

### Everything else looks good

- All components pixel-match the Figma designs (sizes, colors, fonts, shadows)
- `useWebSocket` correctly handles all server message types and protocol (wss/ws)
- `sendQueueAdd` sends all required track fields
- Mid-track join logic (`watch(positionMs, ..., { once: true })`) is correct
- Autoplay unblock overlay is correctly wired
- Tab stubs with named slots for WP07/WP08 are correctly structured
- RAF position tracking, cleanup, and seekTo implementations are solid


## Objectives & Success Criteria

- Room page layout matches Figma design (`specification/design/Page_ Inside Music Room.png`)
- Album art displays at 500×500px with drop shadow
- Track info (title, artist - album) displays below album art
- Now-playing bottom bar shows compact track info, progress bar, play/pause and skip controls
- WebSocket composable connects to room and exposes reactive state
- Audio composable plays tracks via HTML5 Audio, responding to server sync commands
- **Implementation command**: `spec-kitty implement WP06 --base WP05`

## Context & Constraints

- **Design references (CRITICAL)**:
  - `specification/design/Page_ Inside Music Room.png` — full room layout
  - `specification/design/component_ album_art_display.png` and `.json`
  - `specification/design/component_ track_info.png` and `.json`
  - `specification/design/component_ now_playing_controls.png` and `.json`
  - `specification/design/component_ progress_bar.png` and `.json`
  - `specification/design/component_ compact_now_playing_info.png` and `.json`
  - `specification/design/component_ track_controls.png` and `.json`
- **Contracts**: WebSocket protocol in `kitty-specs/001-thumpin-mvp/contracts/api.md`
- **Page dimensions**: 1440×1008px Figma canvas. Album art group on left (~500px), tab panel on right (~550px), now-playing bar at bottom (~107px height), header at top (76px)

## Subtasks & Detailed Guidance

### Subtask T030 – Build MusicRoom.vue page layout

- **Purpose**: Main room page with header, content area (album art + tab panel), and bottom now-playing bar.
- **Steps**:
  1. Update `frontend/src/pages/MusicRoom.vue`:
     - Layout structure (top to bottom):
       - **Header**: Full width, 76px height, white background. Thumpin' logo (left), "ROOM ID" + room ID value (top right, bold). Reference `specification/design/component_ header.png`
       - **Main content**: Flex row — album art group (left, ~500px wide), tab panel (right, ~550px wide)
       - **Now-playing bar**: Fixed to bottom, full width, ~107px height
     - Background: Dark `#060223` with tiled overlay at 20% opacity (same as welcome page)
     - Accept `id` prop from router params
  2. On mount: establish WebSocket connection via `useWebSocket` composable
  3. On unmount: disconnect WebSocket
- **Files**: `frontend/src/pages/MusicRoom.vue`
- **Parallel?**: No — container for all room components

### Subtask T031 – Build AlbumArtDisplay component

- **Purpose**: Large album art display matching the Figma component.
- **Steps**:
  1. Create `frontend/src/components/AlbumArtDisplay.vue`:
     - Props: `thumbnailUrl: string | null`
     - Container: 500×500px, white background fill
     - Image: fills the container, `object-fit: cover`
     - Drop shadow: `0 4px 4px rgba(0, 0, 0, 0.25)` (from Figma)
     - If no thumbnail: show a placeholder (gray background or music note icon)
  2. Reference: `specification/design/component_ album_art_display.png`
- **Files**: `frontend/src/components/AlbumArtDisplay.vue`
- **Parallel?**: Yes — independent presentational component

### Subtask T032 – Build TrackInfo component

- **Purpose**: Track title and artist/album info displayed below the album art.
- **Steps**:
  1. Create `frontend/src/components/TrackInfo.vue`:
     - Props: `title: string`, `artist: string`, `album: string`
     - Layout: 500px wide (matches album art), ~86px height
     - Top line: `{{ title }}` — bold, large font, white
     - Bottom line: `{{ artist }} - {{ album }}` — smaller font, lighter color
     - Reference: `specification/design/component_ track_info.png` and `.json`
  2. Handle missing data: show "No track playing" or empty state
- **Files**: `frontend/src/components/TrackInfo.vue`
- **Parallel?**: Yes — independent presentational component

### Subtask T033 – Build NowPlayingControls component

- **Purpose**: Bottom bar with compact track info, progress bar, and playback controls.
- **Steps**:
  1. Create `frontend/src/components/NowPlayingControls.vue`:
     - Props: `track`, `isPlaying`, `positionMs`, `durationMs`
     - Events: `@pause`, `@resume`, `@skip`
     - Full width, height ~107px, white background
     - Layout (left to right):
       - **Compact track info** (left ~30%): small track title, "artist - album", time stamp (mm:ss)
       - **Playback controls** (center): Play/Pause button (large, purple `#c084fc` circle), Skip Forward button (purple)
       - Play/Pause: toggle icon (▶ / ⏸), circular purple background
       - Skip: ⏭ icon, purple
     - Reference: `specification/design/component_ now_playing_controls.png`, `specification/design/component_ track_controls.png`
  2. Fixed positioning at bottom of viewport
  3. When no track: show empty/disabled state
- **Files**: `frontend/src/components/NowPlayingControls.vue`
- **Parallel?**: Yes — independent presentational component

### Subtask T034 – Build ProgressBar component

- **Purpose**: Visual progress indicator for current track playback.
- **Steps**:
  1. Create `frontend/src/components/ProgressBar.vue`:
     - Props: `positionMs: number`, `durationMs: number`
     - Displays elapsed time `mm:ss` format
     - Visual bar showing proportion played
     - Reference: `specification/design/component_ progress_bar.png`
  2. Integrate into NowPlayingControls
  3. Update position smoothly using `requestAnimationFrame` when playing (don't rely solely on WebSocket updates — interpolate locally)
- **Files**: `frontend/src/components/ProgressBar.vue`
- **Parallel?**: Yes — independent but integrates into T033

### Subtask T035 – Implement useWebSocket composable

- **Purpose**: Manage WebSocket connection to a room, parse server messages, expose reactive state.
- **Steps**:
  1. Create `frontend/src/composables/useWebSocket.ts`:
     ```typescript
     import { ref, reactive } from 'vue'

     export function useWebSocket(roomId: string) {
       const connected = ref(false)
       const currentTrack = ref<Track | null>(null)
       const queue = ref<Track[]>([])
       const isPlaying = ref(false)
       const positionMs = ref(0)
       const lastSyncAt = ref(Date.now())
       const error = ref<string | null>(null)
       let ws: WebSocket | null = null

       function connect() {
         const protocol = location.protocol === 'https:' ? 'wss:' : 'ws:'
         ws = new WebSocket(`${protocol}//${location.host}/ws/${roomId}`)

         ws.onopen = () => { connected.value = true }
         ws.onclose = () => { connected.value = false }
         ws.onmessage = (event) => {
           const data = JSON.parse(event.data)
           handleMessage(data)
         }
       }

       function handleMessage(data: any) {
         switch (data.type) {
           case 'room_state':
             currentTrack.value = data.current_track
             queue.value = data.queue
             isPlaying.value = data.playback.is_playing
             positionMs.value = data.playback.position_ms
             lastSyncAt.value = Date.now()
             break
           case 'playback_command':
             isPlaying.value = data.action === 'resume'
             positionMs.value = data.position_ms
             lastSyncAt.value = Date.now()
             break
           case 'track_changed':
             currentTrack.value = data.track
             positionMs.value = data.position_ms
             lastSyncAt.value = Date.now()
             isPlaying.value = true
             break
           case 'queue_updated':
             queue.value = data.queue
             break
           case 'prefetch':
             // Emit to audio composable
             break
           case 'error':
             error.value = data.message
             break
         }
       }

       function send(message: object) {
         ws?.send(JSON.stringify(message))
       }

       function disconnect() {
         ws?.close()
       }

       return {
         connected, currentTrack, queue, isPlaying,
         positionMs, lastSyncAt, error,
         connect, disconnect, send,
       }
     }
     ```
  2. Expose typed send helpers: `sendPause()`, `sendResume()`, `sendSkip()`, `sendQueueAdd(track)`, `sendQueueRemove(trackId)`, `sendQueueReorder(trackId, newIndex)`, `sendTrackEnded()`
- **Files**: `frontend/src/composables/useWebSocket.ts`
- **Parallel?**: No — core composable used by all room components
- **Notes**: Add TypeScript interfaces for all message types

### Subtask T036 – Implement useAudio composable

- **Purpose**: Manage HTML5 Audio playback, sync with server commands, handle pre-caching.
- **Steps**:
  1. Create `frontend/src/composables/useAudio.ts`:
     ```typescript
     export function useAudio() {
       const audioElement = ref<HTMLAudioElement | null>(null)
       const prefetchElement = ref<HTMLAudioElement | null>(null)
       const currentPositionMs = ref(0)

       function loadTrack(streamUrl: string, startPositionMs: number = 0) {
         if (!audioElement.value) {
           audioElement.value = new Audio()
         }
         audioElement.value.src = streamUrl
         audioElement.value.currentTime = startPositionMs / 1000
         audioElement.value.play().catch(err => {
           console.error('Autoplay blocked:', err)
         })
       }

       function pause() {
         audioElement.value?.pause()
       }

       function resume(positionMs: number) {
         if (audioElement.value) {
           audioElement.value.currentTime = positionMs / 1000
           audioElement.value.play()
         }
       }

       function prefetch(streamUrl: string) {
         prefetchElement.value = new Audio()
         prefetchElement.value.preload = 'auto'
         prefetchElement.value.src = streamUrl
       }

       function swapToPrefetched() {
         if (prefetchElement.value) {
           audioElement.value?.pause()
           audioElement.value = prefetchElement.value
           prefetchElement.value = null
           audioElement.value.play()
         }
       }

       // Update currentPositionMs via requestAnimationFrame
       function startPositionTracking() { ... }

       function cleanup() {
         audioElement.value?.pause()
         audioElement.value = null
         prefetchElement.value = null
       }

       return {
         currentPositionMs,
         loadTrack, pause, resume, prefetch,
         swapToPrefetched, cleanup,
       }
     }
     ```
  2. Wire into MusicRoom.vue:
     - On `room_state`: load current track stream URL at given position
     - On `playback_command` pause/resume: call audio pause/resume
     - On `track_changed`: load new track (or swap prefetched)
     - On `prefetch`: preload next track
     - On audio `ended` event: send `track_ended` to server
  3. Handle autoplay restrictions: if `play()` is rejected, show a "Click to start listening" overlay
- **Files**: `frontend/src/composables/useAudio.ts`, update `frontend/src/pages/MusicRoom.vue`
- **Parallel?**: No — tightly coupled with useWebSocket
- **Notes**: Browser autoplay policies may block initial playback. The overlay is a standard workaround.

## Risks & Mitigations

- **Autoplay restrictions**: Modern browsers block autoplay without user interaction. Mitigation: show a "Click to sync" overlay on first load that triggers `audio.play()` on click.
- **CORS on stream URLs**: YouTube/SoundCloud direct audio URLs may have CORS headers. Since we're using `<audio>` element (not `fetch`), CORS is generally not an issue for playback — but check early.
- **Position drift**: Local `requestAnimationFrame` tracking may drift from server. Sync on every `playback_command`. Acceptable drift for MVP: ~200ms.
- **Design precision**: Reference Figma PNGs for every component. Use browser dev tools to verify pixel-level accuracy.

## Review Guidance

- Compare room page against `specification/design/Page_ Inside Music Room.png`
- Verify album art is 500×500px with drop shadow
- Verify now-playing bar is fixed at bottom with correct layout
- Verify WebSocket connects on room entry and disconnects on leave
- Verify play/pause/skip buttons send correct WebSocket messages
- Verify audio plays from stream URL and syncs with server commands
- Test mid-track join: join after 30s, verify audio starts at correct position

## Activity Log

- 2026-03-27T02:41:36Z – system – lane=planned – Prompt created.
- 2026-03-27T04:04:48Z – claude-wp06 – shell_pid=75460 – lane=doing – Assigned agent via workflow command
- 2026-03-27T04:37:55Z – claude-wp06 – shell_pid=75460 – lane=for_review – Ready for review: Room layout with album art, track info, now playing bar with progress, WebSocket and audio composables, MusicRoom page with tab stubs for WP07/WP08
- 2026-03-27T04:37:58Z – claude – shell_pid=82135 – lane=doing – Started review via workflow command
- 2026-03-27T04:39:49Z – claude – shell_pid=82135 – lane=planned – Moved to planned
- 2026-03-27T04:40:09Z – claude – shell_pid=82135 – lane=for_review – Fixed: prefetch element now uses _createAudio() to preserve ended listener through swap
- 2026-03-27T04:40:12Z – claude – shell_pid=82936 – lane=doing – Started review via workflow command
- 2026-03-27T04:40:17Z – claude – shell_pid=82936 – lane=done – Review passed: all components match Figma, WebSocket/audio composables correct. Fixed prefetch swap bug where ended listener was lost — prefetch element now uses _createAudio().
