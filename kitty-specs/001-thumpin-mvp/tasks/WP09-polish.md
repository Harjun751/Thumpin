---
work_package_id: WP09
title: Frontend — Users Tab, Error Handling & Polish
lane: "done"
dependencies:
- WP07
base_branch: 001-thumpin-mvp-WP07
base_commit: e78404e44562d0978be6eef7df3ef434314ef57b
created_at: '2026-03-27T05:13:25.024435+00:00'
subtasks:
- T048
- T049
- T050
- T051
- T052
phase: Phase 3 - Polish
assignee: ''
agent: "claude"
shell_pid: "99892"
review_status: "approved"
reviewed_by: "Harjun751"
history:
- timestamp: '2026-03-27T02:41:36Z'
  lane: planned
  agent: system
  shell_pid: ''
  action: Prompt generated via /spec-kitty.tasks
requirement_refs:
- FR-016
- FR-018
- FR-019
---

# Work Package Prompt: WP09 – Frontend — Users Tab, Error Handling & Polish

## ⚠️ IMPORTANT: Review Feedback Status

**Read this first if you are implementing this task!**

- **Has review feedback?**: Check the `review_status` field above. If it says `has_feedback`, scroll to the **Review Feedback** section immediately.

---

## Review Feedback

*[This section is empty initially.]*

---

## Objectives & Success Criteria

- Users tab shows "Coming Soon" placeholder
- Track failures and connection issues display visible notifications (no silent failures)
- WebSocket auto-reconnects on disconnect and re-syncs to current playback position
- Invalid room IDs redirect to welcome page with error message
- Visual fidelity validated against all Figma designs
- **Implementation command**: `spec-kitty implement WP09 --base WP08`

## Context & Constraints

- **Spec requirements**: FR-016 (no silent failures), FR-018 (Users tab placeholder), FR-019 (design fidelity), SC-006 (zero silent failures), SC-007 (visual fidelity)
- **Design references**: All files in `specification/design/` — PNG screenshots for visual comparison
- **WebSocket composable**: `useWebSocket` from WP06 handles connection state and error messages
- **This is the final WP** — focus on polish, edge cases, and design validation

## Subtasks & Detailed Guidance

### Subtask T048 – Build Users tab with "Coming Soon" placeholder

- **Purpose**: Placeholder tab for future user list functionality.
- **Steps**:
  1. Create `frontend/src/components/UsersTab.vue`:
     - Simple centered content within the tab panel area
     - Text: "Coming Soon" — styled clearly, possibly with a subtle icon
     - Match the tab panel's styling (white background, same dimensions)
  2. Wire into TabPanel as content for the "USERS" tab
  3. Tab header should show "USERS" and be clickable/active like other tabs
- **Files**: `frontend/src/components/UsersTab.vue`, update `frontend/src/pages/MusicRoom.vue`
- **Parallel?**: Yes — independent component

### Subtask T049 – Implement error notification display

- **Purpose**: Show visible notifications when tracks fail or errors occur (FR-016: no silent failures).
- **Steps**:
  1. Create `frontend/src/components/ErrorNotification.vue`:
     - Props: `message: string`
     - Positioned at top of room view (below header), overlaying content
     - Styling: contrasting background (e.g., red/orange), white text, clear and noticeable
     - Auto-dismiss after 5 seconds with a manual close button (X)
     - Support multiple simultaneous notifications (stack vertically)
  2. In MusicRoom.vue:
     - Watch `error` ref from `useWebSocket` composable
     - When error is set, show ErrorNotification with the error message
     - Clear error after notification is dismissed
  3. Error scenarios to handle:
     - Track failed to load: "Failed to load track: {title}"
     - Connection lost: "Connection lost. Reconnecting..."
     - Connection restored: "Reconnected!" (brief success notification)
- **Files**: `frontend/src/components/ErrorNotification.vue`, update `frontend/src/pages/MusicRoom.vue`
- **Parallel?**: Yes — independent component

### Subtask T050 – Implement WebSocket reconnection handling

- **Purpose**: Auto-reconnect when the WebSocket connection drops, re-sync to current playback.
- **Steps**:
  1. Update `useWebSocket` composable (`frontend/src/composables/useWebSocket.ts`):
     - On `ws.onclose` (unexpected close):
       - Set `connected.value = false`
       - Start reconnection with exponential backoff: 1s, 2s, 4s, 8s, 16s, max 30s
       - Add jitter (random 0-1s) to prevent thundering herd
     - On successful reconnect:
       - Server sends fresh `room_state` which re-syncs everything
       - Set `connected.value = true`
       - Reset backoff timer
     - On intentional disconnect (user leaves room): do NOT reconnect
  2. Expose `reconnecting` ref for UI to show connection status
  3. Max reconnection attempts: 20 (then give up and show "Unable to connect" with a manual retry button)
  4. Log reconnection attempts
- **Files**: `frontend/src/composables/useWebSocket.ts`
- **Parallel?**: Yes — modifies existing composable independently

### Subtask T051 – Implement room-not-found handling

- **Purpose**: Gracefully handle navigating to a non-existent room.
- **Steps**:
  1. In MusicRoom.vue on mount:
     - If WebSocket connection fails with code 4004 ("Room not found"): redirect to welcome page
     - Add query parameter: `/welcome?error=room_not_found`
  2. In WelcomePage.vue:
     - Check for `?error=room_not_found` query parameter on mount
     - If present, show error message: "Room not found. It may have been closed."
     - Clear the query parameter from URL after displaying
  3. Also handle: user manually navigates to `/room/INVALID` (non-existent room ID)
- **Files**: `frontend/src/pages/MusicRoom.vue`, update `frontend/src/pages/WelcomePage.vue`
- **Parallel?**: Yes — independent concern

### Subtask T052 – Visual fidelity review

- **Purpose**: Validate all components against Figma designs to ensure SC-007 compliance.
- **Steps**:
  1. Open the app and compare each page/component against the corresponding Figma PNG:
     - Welcome page vs `specification/design/Example Page_ Welcome.png`
     - Room (Queue tab) vs `specification/design/Page_ Inside Music Room.png`
     - Room (Search tab) vs `specification/design/Page_ Inside Music Room on Search Tab.png`
  2. Check each component individually:
     - Header: `component_ header.png`
     - Logo: `component_ logo and text.png`
     - Album art: `component_ album_art_display.png`
     - Track info: `component_ track_info.png`
     - Now playing controls: `component_ now_playing_controls.png`
     - Track controls (play/skip): `component_ track_controls.png`
     - Progress bar: `component_ progress_bar.png`
     - Compact now playing info: `component_ compact_now_playing_info.png`
     - Queue tab panel: `component_ tab_panel_queue.png`
     - Queue track item: `component_ track_info_queue_variant.png`
     - Search tab: see search tab screenshots
     - Search bar: `component_ search_bar.png`
     - Search result item: `component_ track_info_search_variant.png`
     - Add button: `component_ add button.png`
     - Remove button: `component_ remove button.png`
     - Tab headers: `component_ tab_header_queue_active.png`, `component_ tab_header_search_active.png`
  3. For each component, verify:
     - Colors match hex values exactly
     - Font family, weight, and size match
     - Dimensions (width, height) match within 2px
     - Spacing and padding match
     - Border radius matches
     - Shadows match
  4. Fix any deviations found — update CSS/styles in the relevant components
  5. Document any intentional deviations (e.g., responsiveness additions not in Figma)
- **Files**: Various component files as needed
- **Parallel?**: No — depends on all other frontend WPs being complete
- **Notes**: This is a thorough review pass. Take time to get each component right. The designs are the source of truth.

## Risks & Mitigations

- **Reconnection storm**: If server restarts, all clients reconnect at once. Jitter on backoff mitigates this.
- **Design drift accumulation**: Small deviations compound across components. The visual review in T052 catches these.
- **Notification spam**: If multiple tracks fail rapidly, notifications could pile up. Cap visible notifications at 3, queue the rest.

## Review Guidance

- Click Users tab → shows "Coming Soon"
- Trigger a track error (e.g., invalid source_id) → visible notification appears, auto-dismisses
- Kill the backend → "Connection lost" notification → restart backend → auto-reconnects, "Reconnected!" notification
- Navigate to `/room/NONEXISTENT` → redirects to welcome page with error message
- Side-by-side comparison of every page against Figma PNGs — check colors, sizes, fonts, spacing

## Activity Log

- 2026-03-27T02:41:36Z – system – lane=planned – Prompt created.
- 2026-03-27T05:13:25Z – claude-wp09 – shell_pid=97710 – lane=doing – Assigned agent via workflow command
- 2026-03-27T05:16:16Z – claude-wp09 – shell_pid=97710 – lane=for_review – Ready for review: UsersTab, ErrorNotification toasts, WS reconnection with backoff, room-not-found redirect, visual fidelity reviewed
- 2026-03-27T05:16:19Z – claude – shell_pid=99010 – lane=doing – Started review via workflow command
- 2026-03-27T05:17:22Z – claude – shell_pid=99010 – lane=for_review – Fixed: wasReconnect captured before reset so Reconnected! notification correctly fires
- 2026-03-27T05:17:26Z – claude – shell_pid=99892 – lane=doing – Started review via workflow command
- 2026-03-27T05:17:30Z – claude – shell_pid=99892 – lane=done – Review passed: UsersTab coming soon, ErrorNotification with stacked toasts and TransitionGroup, WS reconnection backoff correct, room-not-found redirect via 4004 close code. Fixed wasReconnect capture order.
