---
work_package_id: WP07
title: Frontend — Queue Tab
lane: "done"
dependencies: [WP06]
base_branch: 001-thumpin-mvp-WP06
base_commit: 0363ad4322f82de5264a01267ac7a578ae9599ef
created_at: '2026-03-27T04:40:24.969633+00:00'
subtasks:
- T037
- T038
- T039
- T040
- T041
phase: Phase 2 - User Stories
assignee: ''
agent: "claude"
shell_pid: "96721"
review_status: "approved"
reviewed_by: "Harjun751"
history:
- timestamp: '2026-03-27T02:41:36Z'
  lane: planned
  agent: system
  shell_pid: ''
  action: Prompt generated via /spec-kitty.tasks
requirement_refs:
- FR-005
- FR-006
- FR-007
- FR-019
---

# Work Package Prompt: WP07 – Frontend — Queue Tab

## ⚠️ IMPORTANT: Review Feedback Status

**Read this first if you are implementing this task!**

- **Has review feedback?**: Check the `review_status` field above. If it says `has_feedback`, scroll to the **Review Feedback** section immediately.

---

## Review Feedback

*[This section is empty initially.]*

---

## Objectives & Success Criteria

- Tab panel with Queue/Search/Users tabs matches Figma design
- Queue tab shows all tracks in the shared queue with track info and remove buttons
- Remove button removes a track for all users in the room
- Reorder allows users to change track order for all users
- **Implementation command**: `spec-kitty implement WP07 --base WP06`

## Context & Constraints

- **Design references (CRITICAL)**:
  - `specification/design/component_ tab_panel_queue.png` and `.json` — full queue tab
  - `specification/design/component_ tab_header_queue_active.png` and `.json` — active Queue tab header
  - `specification/design/component_ tab_header_search_active.png` and `.json` — active Search tab header (for inactive state reference)
  - `specification/design/component_ track_info_queue_variant.png` and `.json` — queue track item
  - `specification/design/component_ remove button.png` and `.json` — red remove button
- **Tab panel**: 550px wide, white background, positioned right of album art
- **WebSocket**: Queue operations go through `useWebSocket.send()` and react to `queue_updated` messages

## Subtasks & Detailed Guidance

### Subtask T037 – Build TabPanel component

- **Purpose**: Tabbed container for Queue, Search, and Users sections.
- **Steps**:
  1. Create `frontend/src/components/TabPanel.vue`:
     - Props: `activeTab: string` (default: 'queue')
     - Events: `@tab-change(tab: string)`
     - Container: 550px wide, ~705px height (from Figma), white background
     - Tab header bar at top with three tabs: "QUEUE", "SEARCH", "USERS"
     - Active tab: highlighted with colored underline/background (red/purple for Queue per Figma)
     - Inactive tabs: muted styling
     - Slot for tab content below headers
  2. Reference: `specification/design/component_ tab_header_queue_active.png` for active state styling
  3. Tab text: uppercase, Sarpanch font or similar bold sans-serif
- **Files**: `frontend/src/components/TabPanel.vue`
- **Parallel?**: No — container for tab content

### Subtask T038 – Build Queue tab content

- **Purpose**: Scrollable list of queued tracks.
- **Steps**:
  1. In MusicRoom.vue or a dedicated QueueTab component:
     - Render `queue` from `useWebSocket` composable as a vertical list
     - Each item uses `TrackInfoQueueVariant` component
     - Scrollable if items overflow the tab panel height
     - Empty state: show "Queue is empty. Search for tracks to add!" message
  2. Wire the queue reactive ref to the list rendering
- **Files**: `frontend/src/pages/MusicRoom.vue` or `frontend/src/components/QueueTab.vue`
- **Parallel?**: No — depends on T037

### Subtask T039 – Build TrackInfoQueueVariant component

- **Purpose**: Individual queue item showing track info with a remove button.
- **Steps**:
  1. Create `frontend/src/components/TrackInfoQueueVariant.vue`:
     - Props: `track: Track`, `index: number`
     - Events: `@remove(trackId: string)`, `@move(trackId: string, newIndex: number)`
     - Layout (horizontal):
       - Small thumbnail (left, square, ~50-60px based on Figma)
       - Track info (middle):
         - Title: bold, white/dark text
         - Album title: smaller, muted
         - Artist name: smaller, muted
       - Remove button (right): red/pink square with X or trash icon
     - Reference: `specification/design/component_ track_info_queue_variant.png`
  2. Style per Figma: dark background rows, white text, clear visual hierarchy
- **Files**: `frontend/src/components/TrackInfoQueueVariant.vue`
- **Parallel?**: Yes — presentational component

### Subtask T040 – Queue remove functionality

- **Purpose**: Allow users to remove tracks from the queue.
- **Steps**:
  1. On remove button click in `TrackInfoQueueVariant`:
     - Emit `remove` event with `track.id`
     - Parent sends WebSocket message: `{ type: "queue_remove", track_id: "..." }`
  2. UI updates reactively when server broadcasts `queue_updated`
  3. No optimistic update needed — server response is fast enough
  4. Handle edge case: removing a track that was already removed (ignore gracefully)
- **Files**: `frontend/src/components/TrackInfoQueueVariant.vue`, `frontend/src/pages/MusicRoom.vue`
- **Parallel?**: No — depends on T039

### Subtask T041 – Queue reorder functionality

- **Purpose**: Allow users to change the play order of queued tracks.
- **Steps**:
  1. Implement reorder mechanism. Options (choose simplest that matches design):
     - **Option A: Drag and drop** — use a library like `vuedraggable` or `@vueuse/integrations/useSortable`
     - **Option B: Up/Down buttons** — add subtle arrow buttons to each queue item
  2. On reorder:
     - Send WebSocket message: `{ type: "queue_reorder", track_id: "...", new_index: N }`
     - Wait for server `queue_updated` broadcast to confirm
  3. Visual feedback during drag (if drag-and-drop): show insertion indicator
  4. Handle edge cases:
     - Moving to same position: no-op
     - Moving past queue boundaries: clamp to valid range
- **Files**: `frontend/src/components/QueueTab.vue` or `frontend/src/pages/MusicRoom.vue`, possibly `package.json` if adding a drag library
- **Parallel?**: No — depends on T038
- **Notes**: Drag-and-drop provides better UX but adds a dependency. Up/down buttons are simpler. Choose based on MVP scope — either is acceptable.

## Risks & Mitigations

- **Drag-and-drop complexity**: If library integration is complex, fall back to up/down move buttons
- **Rapid queue mutations**: Server handles concurrency with locks. UI just reacts to server broadcasts.
- **Large queues**: If queue has 50+ tracks, ensure list scrolls smoothly. Use CSS `overflow-y: auto` on the tab content area.

## Review Guidance

- Compare queue tab against `specification/design/Page_ Inside Music Room.png` (right panel)
- Verify tab headers match Figma styling (active/inactive states)
- Verify queue items show thumbnail, title, album, artist, remove button
- Test: add tracks via search → appear in queue. Click remove → track disappears for all users.
- Test: reorder tracks → new order reflected for all users

## Activity Log

- 2026-03-27T02:41:36Z – system – lane=planned – Prompt created.
- 2026-03-27T04:40:25Z – claude-wp07 – shell_pid=83152 – lane=doing – Assigned agent via workflow command
- 2026-03-27T04:45:22Z – claude-wp07 – shell_pid=83152 – lane=for_review – Ready for review: QueueTab with TrackInfoQueueVariant, remove + up/down reorder, wired into MusicRoom
- 2026-03-27T05:11:43Z – claude – shell_pid=96721 – lane=doing – Started review via workflow command
- 2026-03-27T05:12:19Z – claude – shell_pid=96721 – lane=done – Review passed: TrackInfoQueueVariant matches Figma (31x33 remove btn, 70px rows, #830202 bg), QueueTab empty state + clamped reorder, correctly wired into MusicRoom
