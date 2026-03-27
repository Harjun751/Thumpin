---
work_package_id: WP08
title: Frontend — Search Tab
lane: "done"
dependencies: [WP06]
base_branch: 001-thumpin-mvp-WP06
base_commit: 0363ad4322f82de5264a01267ac7a578ae9599ef
created_at: '2026-03-27T04:45:25.453577+00:00'
subtasks:
- T042
- T043
- T044
- T045
- T046
- T047
phase: Phase 2 - User Stories
assignee: ''
agent: "claude"
shell_pid: "97046"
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
- FR-005
- FR-019
---

# Work Package Prompt: WP08 – Frontend — Search Tab

## ⚠️ IMPORTANT: Review Feedback Status

**Read this first if you are implementing this task!**

- **Has review feedback?**: Check the `review_status` field above. If it says `has_feedback`, scroll to the **Review Feedback** section immediately.

---

## Review Feedback

*[This section is empty initially.]*

---

## Objectives & Success Criteria

- Search tab matches Figma design (`specification/design/Page_ Inside Music Room on Search Tab.png`)
- Search bar accepts text input and triggers search on submit
- Results display track info with source name, source logo, and an add button
- Add button adds the track to the shared queue for all users
- Empty results and error states are handled
- **Implementation command**: `spec-kitty implement WP08 --base WP06`

## Context & Constraints

- **Design references (CRITICAL)**:
  - `specification/design/Page_ Inside Music Room on Search Tab.png` — full page with search tab active
  - `specification/design/component_ search_bar.png` and `.json` — search input with icon
  - `specification/design/component_ track_info_search_variant.png` and `.json` — search result item
  - `specification/design/component_ tab_header_search_active.png` and `.json` — active search tab header
  - `specification/design/component_ add button.png` and `.json` — green add button
- **API**: `GET /api/search?q={query}&limit=10` — returns combined YouTube + SoundCloud results
- **WebSocket**: Adding to queue sends `queue_add` message (not REST)
- **Source logos**: Need static assets at `/assets/youtube-logo.svg` and `/assets/soundcloud-logo.svg`

## Subtasks & Detailed Guidance

### Subtask T042 – Build Search tab content layout

- **Purpose**: Container for search bar and results list within the tab panel.
- **Steps**:
  1. Create `frontend/src/components/SearchTab.vue`:
     - Layout (vertical):
       - SearchBar component at top
       - Results list below (scrollable)
     - States: empty (initial), loading (searching), results, no results, error
  2. Wire into MusicRoom.vue's TabPanel as the content for the "SEARCH" tab
- **Files**: `frontend/src/components/SearchTab.vue`, update `frontend/src/pages/MusicRoom.vue`
- **Parallel?**: No — container for search components

### Subtask T043 – Build SearchBar component

- **Purpose**: Text input for search queries matching Figma styling.
- **Steps**:
  1. Create `frontend/src/components/SearchBar.vue`:
     - Props: none (manages own state)
     - Events: `@search(query: string)`
     - Layout:
       - Full width within tab panel
       - Text input: placeholder "Enter Search Term Here"
       - Search icon (magnifying glass) on right side of input
       - Dark background, white text, styled per Figma
     - Behavior:
       - Emit `search` event on Enter key press
       - Emit `search` event on search icon click
       - Do NOT search on every keystroke (debounce is unnecessary — explicit submit only)
     - Reference: `specification/design/component_ search_bar.png`
  2. Clear input visual styling: match border, padding, font size from Figma
- **Files**: `frontend/src/components/SearchBar.vue`
- **Parallel?**: Yes — independent presentational component

### Subtask T044 – Build TrackInfoSearchVariant component

- **Purpose**: Individual search result showing track info, source, and add button.
- **Steps**:
  1. Create `frontend/src/components/TrackInfoSearchVariant.vue`:
     - Props: `result: TrackSearchResult`
     - Events: `@add(result: TrackSearchResult)`
     - Layout (horizontal):
       - Small thumbnail (left, square, ~50-60px)
       - Track info (middle):
         - Title: bold, white/dark text
         - Album title: smaller, muted
         - Artist name: smaller, muted
         - Source info: source name text + source logo icon (e.g., "YouTube" + YT logo)
       - Add button (right): green square with + icon
     - Reference: `specification/design/component_ track_info_search_variant.png`
  2. Source logos: display as small icons next to source name
     - `{{ SOURCE_NAME }}` + `{{ SOURCE_LOGO }}` per Figma placeholders
- **Files**: `frontend/src/components/TrackInfoSearchVariant.vue`
- **Parallel?**: Yes — independent presentational component

### Subtask T045 – Implement search API call and results display

- **Purpose**: Call the search endpoint and populate results list.
- **Steps**:
  1. In `SearchTab.vue`, on `@search` event from SearchBar:
     ```typescript
     async function handleSearch(query: string) {
       if (!query.trim()) return
       loading.value = true
       error.value = null
       try {
         const response = await fetch(`/api/search?q=${encodeURIComponent(query)}&limit=10`)
         if (!response.ok) throw new Error('Search failed')
         const data = await response.json()
         results.value = data.results
       } catch (err) {
         error.value = 'Search failed. Please try again.'
       } finally {
         loading.value = false
       }
     }
     ```
  2. Render results as a list of `TrackInfoSearchVariant` components
  3. Show loading spinner/indicator while searching
  4. Add to `frontend/src/services/api.ts` if preferred:
     ```typescript
     export async function searchTracks(query: string, limit = 10) {
       const res = await fetch(`/api/search?q=${encodeURIComponent(query)}&limit=${limit}`)
       if (!res.ok) throw new Error('Search failed')
       return res.json()
     }
     ```
- **Files**: `frontend/src/components/SearchTab.vue`, optionally `frontend/src/services/api.ts`
- **Parallel?**: No — depends on T042, T043

### Subtask T046 – Implement add-to-queue functionality

- **Purpose**: Add a search result to the shared queue via WebSocket.
- **Steps**:
  1. On `@add` event from `TrackInfoSearchVariant`:
     ```typescript
     function handleAdd(result: TrackSearchResult) {
       websocket.send({
         type: 'queue_add',
         source: result.source,
         source_id: result.source_id,
         title: result.title,
         artist: result.artist,
         album: result.album,
         duration_ms: result.duration_ms,
         thumbnail_url: result.thumbnail_url,
       })
     }
     ```
  2. Visual feedback: briefly disable/highlight the add button after click to prevent double-adds
  3. Queue update is received via `queue_updated` WebSocket broadcast — no need to manually update UI
  4. If this is the first track added (no current track playing), the server will auto-start playback
- **Files**: `frontend/src/components/SearchTab.vue`, `frontend/src/pages/MusicRoom.vue`
- **Parallel?**: No — depends on T044, T045

### Subtask T047 – Handle empty results and search errors

- **Purpose**: User-friendly states for no results and failures.
- **Steps**:
  1. **No results**: Show centered message like "No results found for '[query]'. Try a different search term."
  2. **Search error**: Show error message like "Search failed. Please try again." with option to retry
  3. **Initial state** (no search yet): Show helpful prompt like "Search YouTube and SoundCloud for tracks to add to the queue"
  4. Style these states consistently with the dark theme
- **Files**: `frontend/src/components/SearchTab.vue`
- **Parallel?**: No — depends on T045

## Risks & Mitigations

- **Slow search results**: yt-dlp can take 2-5 seconds. Show loading state immediately. Consider a 10s client-side timeout with error message.
- **Large result sets**: Limit to 10 per connector. Results list is scrollable within tab panel.
- **Missing source logos**: Include fallback text-only display if SVG assets aren't available yet. Create simple placeholder SVGs.
- **Double-click on add**: Disable button briefly after click or track added IDs to prevent duplicate adds.

## Review Guidance

- Compare search tab against `specification/design/Page_ Inside Music Room on Search Tab.png`
- Verify search bar matches Figma: placeholder text, search icon, sizing
- Verify search results show: thumbnail, title, album, artist, source name + logo, add button
- Verify add button is green per Figma design
- Test: search for a term → results appear from YouTube and SoundCloud → click add → track appears in queue
- Test: search with no results → "No results found" message
- Test: search while offline/backend down → error message

## Activity Log

- 2026-03-27T02:41:36Z – system – lane=planned – Prompt created.
- 2026-03-27T04:45:25Z – claude-wp08 – shell_pid=88100 – lane=doing – Assigned agent via workflow command
- 2026-03-27T05:11:39Z – claude-wp08 – shell_pid=88100 – lane=for_review – Ready for review: SearchBar, TrackInfoSearchVariant, SearchTab with 5 states, wired into MusicRoom
- 2026-03-27T05:12:22Z – claude – shell_pid=97046 – lane=doing – Started review via workflow command
- 2026-03-27T05:13:05Z – claude – shell_pid=97046 – lane=done – Review passed: SearchBar/TrackInfoSearchVariant/SearchTab all match Figma, 5 search states handled, add-to-queue correctly sends queue_add via WebSocket
