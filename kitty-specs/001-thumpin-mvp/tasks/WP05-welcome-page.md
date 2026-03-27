---
work_package_id: WP05
title: Frontend — Welcome Page
lane: "done"
dependencies: [WP01]
base_branch: 001-thumpin-mvp-WP01
base_commit: 737bbd815490ac6aa08abd61f1cf3347a1fa2083
created_at: '2026-03-27T03:58:53.350168+00:00'
subtasks:
- T023
- T024
- T025
- T026
- T027
- T028
- T029
phase: Phase 2 - User Stories
assignee: ''
agent: "claude-reviewer"
shell_pid: "75134"
review_status: "approved"
reviewed_by: "Harjun751"
history:
- timestamp: '2026-03-27T02:41:36Z'
  lane: planned
  agent: system
  shell_pid: ''
  action: Prompt generated via /spec-kitty.tasks
requirement_refs:
- FR-002
- FR-017
- FR-019
---

# Work Package Prompt: WP05 – Frontend — Welcome Page

## ⚠️ IMPORTANT: Review Feedback Status

**Read this first if you are implementing this task!**

- **Has review feedback?**: Check the `review_status` field above. If it says `has_feedback`, scroll to the **Review Feedback** section immediately.

---

## Review Feedback

*[This section is empty initially.]*

---

## Objectives & Success Criteria

- Welcome page matches the Figma design (`specification/design/Example Page_ Welcome.png`) in layout, colors, fonts, and sizing
- Users can join a room by entering a room ID
- Users can create a public room
- "What is this?" explainer section is present
- Error states are handled (invalid room ID, room not found, empty input)
- **Implementation command**: `spec-kitty implement WP05 --base WP01`

## Context & Constraints

- **Design reference (CRITICAL)**: `specification/design/Example Page_ Welcome.png` and `specification/design/Example Page: Welcome.json` — these are the source of truth for visual implementation
- **Design fidelity**: FR-019 and SC-007 require precise matching of layout, sizing, spacing, colors, and fonts
- **Color scheme**: Background `#060223`, accent purple `#c084fc`, input gray `#474747`, placeholder text `#878787`
- **Fonts**: Sarpanch (Black, weight 900) for headings; Inter (Regular, weight 400) for body text
- **Contracts**: `POST /api/rooms` for room creation, `GET /api/rooms/{id}` for room validation
- **Page dimensions**: Design is 1440×1024px canvas — implement responsively but match desktop layout precisely

## Subtasks & Detailed Guidance

### Subtask T023 – Configure Vue Router

- **Purpose**: Set up routing for the application with welcome and room pages.
- **Steps**:
  1. Update `frontend/src/router/index.ts`:
     ```typescript
     import { createRouter, createWebHistory } from 'vue-router'
     import WelcomePage from '@/pages/WelcomePage.vue'
     import MusicRoom from '@/pages/MusicRoom.vue'

     const router = createRouter({
       history: createWebHistory(),
       routes: [
         { path: '/', name: 'welcome', component: WelcomePage },
         { path: '/room/:id', name: 'room', component: MusicRoom, props: true },
       ],
     })

     export default router
     ```
  2. Ensure `App.vue` uses `<router-view />` for page rendering
- **Files**: `frontend/src/router/index.ts`, `frontend/src/App.vue`
- **Parallel?**: No — prerequisite for navigation

### Subtask T024 – Build WelcomePage.vue layout

- **Purpose**: Create the main welcome page container with the dark background and tiled image overlay matching Figma.
- **Steps**:
  1. Create/update `frontend/src/pages/WelcomePage.vue`:
     - Full viewport height, dark background color `#060223`
     - Tiled background image overlay at 20% opacity (use a subtle pattern or leave as solid color for MVP if pattern asset unavailable)
     - Center content vertically and horizontally
     - Layout order (top to bottom): Header bar → "Join A Room" section → "Create A Room" section → "What is this?" section
  2. Apply global styles:
     - Set `body` margin/padding to 0
     - Set default font family
  3. Reference `specification/design/Example Page_ Welcome.png` for exact spacing between sections
- **Files**: `frontend/src/pages/WelcomePage.vue`
- **Parallel?**: No — container for T025-T028

### Subtask T025 – Build LogoAndText component

- **Purpose**: Header bar with Thumpin' logo and "Online Jukebox" subtitle.
- **Steps**:
  1. Create `frontend/src/components/LogoAndText.vue`:
     - Reference: `specification/design/component_ logo and text.png` and `specification/design/component: logo and text.json`
     - White background bar, full width (1440px on Figma → 100% width)
     - Height: 76px (from header component in Figma)
     - Contains: Logo icon (top-left) + "Thumpin'" text + "ONLINE JUKEBOX" subtitle text
     - Thumpin' text: Sarpanch font, bold
     - Position: Top of page, fixed or sticky
  2. For the logo icon: use a placeholder SVG or text-based logo initially. Can be replaced with actual asset later.
- **Files**: `frontend/src/components/LogoAndText.vue`
- **Parallel?**: Yes — independent component
- **Notes**: The header component is reused in the room view with slight differences (room ID shown). Build it flexibly.

### Subtask T026 – "Join A Room" section

- **Purpose**: Allow users to enter a room ID and navigate to that room.
- **Steps**:
  1. In `WelcomePage.vue`, create the "Join A Room" section:
     - "Join A Room" heading: Sarpanch font, weight 900, size ~70px, color `#c084fc`
     - Room ID text input:
       - Width: 332px, height: 60px
       - Background: `#474747`, border-radius: 10px
       - Placeholder text "Room ID..." in color `#878787`, font Inter, size ~40px
       - Text input color: white
     - Submit behavior: on Enter key, validate and navigate to `/room/{input}`
  2. Before navigation, call `GET /api/rooms/{id}`:
     - If 200: navigate to room
     - If 404: show error message
     - If empty input: show validation message
  3. Create an API service module `frontend/src/services/api.ts` with:
     ```typescript
     const API_BASE = '/api'

     export async function checkRoom(roomId: string): Promise<boolean> {
       const res = await fetch(`${API_BASE}/rooms/${roomId}`)
       return res.ok
     }

     export async function createRoom(): Promise<string> {
       const res = await fetch(`${API_BASE}/rooms`, { method: 'POST' })
       const data = await res.json()
       return data.room_id
     }
     ```
- **Files**: `frontend/src/pages/WelcomePage.vue`, `frontend/src/services/api.ts`
- **Parallel?**: Yes — can build alongside T027, T028
- **Notes**: Match exact input dimensions and styling from Figma

### Subtask T027 – "Create A Room" section

- **Purpose**: Allow users to create a new public room with one click.
- **Steps**:
  1. In `WelcomePage.vue`, create the "Create A Room" section:
     - "Create A Room" heading: Sarpanch font, weight 900, size ~70px, color `#c084fc`
     - "Public" button:
       - Width: 234px, height: 104px
       - Background: `#c084fc`, border-radius: 5px
       - Text "Public": Sarpanch font, weight 900, size ~40px, color `#000000`
     - On click: call `POST /api/rooms` → get room_id → navigate to `/room/{room_id}`
  2. Show loading state on button while room is being created
  3. Note: "Private" button from Figma design is **excluded from MVP** — do not include it
- **Files**: `frontend/src/pages/WelcomePage.vue`
- **Parallel?**: Yes — independent section
- **Notes**: Only the "Public" button. Private rooms are out of MVP scope.

### Subtask T028 – "What is this?" explainer section

- **Purpose**: Informational section explaining what Thumpin' is.
- **Steps**:
  1. In `WelcomePage.vue`, create the "What is this?" section:
     - "What is this?" heading: Sarpanch font, weight 900, size ~40px, color `#c084fc`
     - Description text:
       ```
       Thumpin' is an online media player that allows you to create a unified
       music queue that allows anyone to add to. Great for parties with no DJ,
       hanging out online, or just discovering music with strangers!

       If this sounds good to you, what are you waiting for? Grab some friends
       and get THUMPIN'!
       ```
     - Text font: Inter and Sarpanch mixed (see Figma JSON for exact styling), size ~32px
     - Width: ~1270px, color: white/purple mix
  2. Match text layout and emphasis from the Figma design
- **Files**: `frontend/src/pages/WelcomePage.vue`
- **Parallel?**: Yes — independent section

### Subtask T029 – Welcome page error handling

- **Purpose**: Handle invalid room IDs and failed room creation gracefully.
- **Steps**:
  1. Add error state to WelcomePage:
     - Show inline error message below room ID input when:
       - Input is empty and user tries to submit
       - Room ID not found (404 from API)
     - Error text: red or contrasting color, clear message like "Room not found. Check the ID and try again."
  2. Handle URL query params for error state:
     - If redirected from room with `?error=not_found`, show the error message on load
  3. Handle API failure on room creation:
     - If `POST /api/rooms` fails, show error message
  4. Log errors to console
- **Files**: `frontend/src/pages/WelcomePage.vue`
- **Parallel?**: No — depends on T026, T027

## Risks & Mitigations

- **Font loading delay**: Use `font-display: swap` to prevent flash of invisible text. Preload Sarpanch font.
- **Design accuracy**: Compare each section against the Figma PNG pixel by pixel. Use browser dev tools to verify exact sizes.
- **API unavailability during dev**: Use Vite's dev proxy to forward `/api` calls to backend. If backend isn't running, show connection error.

## Review Guidance

- Open `http://localhost` and compare against `specification/design/Example Page_ Welcome.png`
- Verify colors match exactly: background `#060223`, buttons `#c084fc`, input `#474747`
- Verify font sizes and weights: Sarpanch 900 for headings, Inter 400 for body
- Verify element dimensions: input 332×60px, Public button 234×104px
- Test: enter valid room ID → navigates to room. Enter invalid ID → shows error. Empty submit → shows validation message.
- Test: click "Public" → creates room → navigates to room view

## Activity Log

- 2026-03-27T02:41:36Z – system – lane=planned – Prompt created.
- 2026-03-27T03:58:53Z – claude-wp05 – shell_pid=73648 – lane=doing – Assigned agent via workflow command
- 2026-03-27T04:02:23Z – claude-wp05 – shell_pid=73648 – lane=for_review – Ready for review: WelcomePage with exact Figma sizing (headings 70px Sarpanch 900, input 332x60 #474747, Public button 234x104 #c084fc), AppHeader with boombox SVG + logo text, api.ts service, background.png tiled texture, error handling for all states.
- 2026-03-27T04:04:08Z – claude-reviewer – shell_pid=75134 – lane=doing – Started review via workflow command
- 2026-03-27T04:04:44Z – claude-reviewer – shell_pid=75134 – lane=done – Review passed: WelcomePage with exact Figma dimensions (70px headings, 332x60 input, 234x104 Public button), AppHeader reusable component with boombox SVG and correct typography, api.ts service, tiled background texture at 20% opacity via ::before, full error handling including ?error query param. Design-faithful implementation.
