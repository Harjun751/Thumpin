# Feature Specification: Thumpin' MVP

**Feature Branch**: `001-thumpin-mvp`
**Created**: 2026-03-27
**Status**: Draft
**Input**: Self-hosted multi-user web app for listening to music together with a shared queue, public rooms, and YouTube/SoundCloud connectors.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Join and Listen in a Public Room (Priority: P1)

A user visits Thumpin' and enters a room ID on the welcome page to join an existing public room. Upon joining, they are placed into the room mid-track at the current playback position, hearing exactly what everyone else hears in real time. They see the currently-playing track's album art, title, artist, and album, along with the shared queue of upcoming tracks.

**Why this priority**: The core value proposition — listening to music together in sync — depends on joining a room and hearing playback in real time.

**Independent Test**: Can be fully tested by creating a room, playing a track, then joining from a second browser session and verifying audio sync and queue visibility.

**Acceptance Scenarios**:

1. **Given** a public room exists with a track playing, **When** a user enters the room ID on the welcome page and submits, **Then** they are placed into the room and hear the track at the current playback position.
2. **Given** a user has joined a room, **When** they look at the room view, **Then** they see the album art, track title, artist name, album title, a progress bar, and playback controls at the bottom.
3. **Given** a user has joined a room, **When** they view the Queue tab, **Then** they see all tracks currently in the shared queue with track title, album, and artist for each entry.
4. **Given** a room exists but no tracks are queued, **When** a user joins, **Then** they see an empty queue state and no playback controls are active.

---

### User Story 2 - Create a Public Room (Priority: P1)

A user visits the welcome page and creates a new public room. They are placed into the newly created room as its first participant. The room is assigned an ID that can be shared with others.

**Why this priority**: Without room creation, no listening sessions can begin. This is a prerequisite for all other functionality.

**Independent Test**: Can be tested by clicking "Public" on the welcome page and verifying a room is created with a visible room ID.

**Acceptance Scenarios**:

1. **Given** a user is on the welcome page, **When** they click the "Public" button under "Create A Room", **Then** a new public room is created and the user is placed inside it.
2. **Given** a user has created a room, **When** they look at the header, **Then** they see the room ID displayed so it can be shared with others.
3. **Given** a user creates a room, **When** no tracks have been added yet, **Then** the queue is empty and no track is playing.

---

### User Story 3 - Search and Add Tracks to Queue (Priority: P1)

A user inside a room switches to the Search tab, types a search term, and sees results from YouTube and SoundCloud. Each result shows the track title, album, artist, source name, and source logo. The user clicks the add button on a result to add it to the shared queue. All users in the room see the track appear in the queue.

**Why this priority**: Without the ability to find and add music, the shared queue has no content. Search is the primary way users populate the queue.

**Independent Test**: Can be tested by joining a room, searching for a song, adding it, and verifying it appears in the queue for all connected users.

**Acceptance Scenarios**:

1. **Given** a user is in a room, **When** they click the Search tab, **Then** they see a search bar with placeholder text and an empty results area.
2. **Given** a user is on the Search tab, **When** they enter a search term and submit, **Then** results from YouTube and SoundCloud are displayed showing track title, album title, artist name, source name, and source logo for each result.
3. **Given** search results are displayed, **When** the user clicks the add button on a result, **Then** the track is added to the end of the shared queue and all users in the room see it appear.
4. **Given** a search returns no results, **When** the user views the results area, **Then** they see a clear indication that no results were found.

---

### User Story 4 - Shared Playback Controls (Priority: P1)

Any user in a room can pause or resume the currently-playing track, and the action applies to all users in the room simultaneously. When a track finishes, the next track in the queue begins automatically. The now-playing bar at the bottom shows the current track info, a progress bar, and play/pause and skip-forward controls.

**Why this priority**: Shared playback control is central to the collaborative listening experience. Without it, users cannot meaningfully interact with the session.

**Independent Test**: Can be tested by having two users in a room, one presses pause, and verifying playback stops for both. Then resume, and verify it resumes for both at the same position.

**Acceptance Scenarios**:

1. **Given** a track is playing in a room with multiple users, **When** any user clicks pause, **Then** playback pauses for all users in the room at the same position.
2. **Given** a track is paused, **When** any user clicks play/resume, **Then** playback resumes for all users from the paused position.
3. **Given** a track is playing, **When** it reaches the end, **Then** the next track in the queue begins playing automatically for all users within 1 second.
4. **Given** a track is playing, **When** any user clicks the skip-forward button, **Then** the current track stops and the next track in the queue begins for all users.
5. **Given** no tracks remain in the queue, **When** the current track ends, **Then** playback stops and the now-playing bar reflects that nothing is playing.

---

### User Story 5 - Remove Tracks from Queue (Priority: P2)

A user viewing the Queue tab can remove any track from the queue by clicking the remove button on that track's entry. The track is removed for all users in the room.

**Why this priority**: Queue curation is important for the shared experience, but is secondary to the ability to add and play tracks.

**Independent Test**: Can be tested by adding tracks to a queue, removing one, and verifying it disappears for all connected users.

**Acceptance Scenarios**:

1. **Given** a queue has multiple tracks, **When** a user clicks the remove button on a track, **Then** the track is removed from the queue for all users.
2. **Given** a queue has one track remaining (not currently playing), **When** a user removes it, **Then** the queue becomes empty.
3. **Given** a track is currently playing, **When** a user removes a different queued track, **Then** the currently-playing track is unaffected.

---

### User Story 6 - Reorder Tracks in Queue (Priority: P2)

A user can reorder tracks in the queue to change the play order. The reordered queue is reflected for all users in the room in real time.

**Why this priority**: Reordering lets users curate the listening experience, but the app is still functional without it.

**Independent Test**: Can be tested by adding multiple tracks, reordering them, and verifying the new order is reflected for all users.

**Acceptance Scenarios**:

1. **Given** a queue has multiple tracks, **When** a user reorders a track to a different position, **Then** the new order is reflected for all users in the room.
2. **Given** a queue has tracks, **When** a user moves a track to the top of the queue, **Then** that track becomes the next track to play after the current one finishes.

---

### User Story 7 - Welcome Page Experience (Priority: P2)

A user arrives at the Thumpin' welcome page and sees options to join a room (by entering a room ID) or create a public room. A "What is this?" section explains what Thumpin' is. The page uses the Thumpin' branding (logo, name, "Online Jukebox" subtitle) in the header.

**Why this priority**: The welcome page is the entry point but is straightforward compared to the core room functionality.

**Independent Test**: Can be tested by navigating to the root URL and verifying all elements are present and functional.

**Acceptance Scenarios**:

1. **Given** a user navigates to the application root, **When** the welcome page loads, **Then** they see the Thumpin' logo and header, "Join A Room" with a room ID input, "Create A Room" with a "Public" button, and a "What is this?" explainer section.
2. **Given** a user is on the welcome page, **When** they enter an invalid or non-existent room ID and submit, **Then** they see a clear error message indicating the room was not found.
3. **Given** a user is on the welcome page, **When** they submit an empty room ID, **Then** they are prompted to enter a valid room ID.

---

### User Story 8 - Users Tab Placeholder (Priority: P3)

The room view includes a "Users" tab alongside Queue and Search. When a user clicks on it, they see a "Coming Soon" message indicating this feature is not yet available.

**Why this priority**: This is a placeholder for future functionality with minimal implementation effort.

**Independent Test**: Can be tested by clicking the Users tab and verifying the "Coming Soon" message displays.

**Acceptance Scenarios**:

1. **Given** a user is in a room, **When** they click the "Users" tab, **Then** they see a "Coming Soon" placeholder message.

---

### Edge Cases

- What happens when a user tries to join a room that has been closed or no longer exists? They should see a clear error on the welcome page.
- What happens when the YouTube or SoundCloud connector fails to return results for a search? The user should see an error message indicating the source is unavailable, not a silent failure.
- What happens when a track fails to load or play? The system must notify all users in the room that the track could not be played (no silent failures per NFR #2) and automatically advance to the next track.
- What happens when all users leave a room? The room may persist briefly but should eventually be cleaned up.
- What happens when a user's connection drops mid-session? On reconnect, they should rejoin at the current playback position.
- What happens when two users simultaneously try to reorder or remove the same track? The system should handle concurrent modifications gracefully without corrupting the queue state.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST allow users to create public rooms that are assigned a unique, shareable room ID.
- **FR-002**: System MUST allow users to join an existing public room by entering its room ID on the welcome page.
- **FR-003**: System MUST synchronize audio playback across all users in a room in real time, so that joining users hear the track at its current playback position.
- **FR-004**: System MUST support searching for tracks across YouTube and SoundCloud connectors simultaneously, displaying results with track title, album title, artist name, source name, and source logo.
- **FR-005**: System MUST allow any user in a room to add a search result to the shared queue, and the addition must be visible to all users in real time.
- **FR-006**: System MUST allow any user in a room to remove a track from the queue, and the removal must be reflected for all users in real time.
- **FR-007**: System MUST allow any user in a room to reorder tracks in the queue, and the new order must be reflected for all users in real time.
- **FR-008**: System MUST allow any user in a room to pause the currently-playing track, pausing playback for all users simultaneously.
- **FR-009**: System MUST allow any user in a room to resume a paused track, resuming playback for all users from the paused position.
- **FR-010**: System MUST allow any user to skip to the next track in the queue, advancing playback for all users.
- **FR-011**: System MUST automatically advance to the next queued track when the current track ends, with a transition time of 1 second or less.
- **FR-012**: System MUST pre-cache upcoming tracks in the queue to ensure sub-1-second transitions between tracks.
- **FR-013**: System MUST display the currently-playing track's album art, title, artist, and album in the room view.
- **FR-014**: System MUST display a progress bar showing current playback position for the playing track.
- **FR-015**: System MUST show a now-playing control bar at the bottom of the room view with track info, progress, play/pause, and skip-forward controls.
- **FR-016**: System MUST clearly notify users when a track fails to load or play — silent failures are not acceptable.
- **FR-017**: System MUST display the welcome page with Thumpin' branding, room join (by ID), public room creation, and a "What is this?" explainer section.
- **FR-018**: System MUST include a "Users" tab in the room view that displays a "Coming Soon" placeholder message.
- **FR-019**: The frontend MUST faithfully implement the provided Figma designs in terms of layout, sizing, spacing, color scheme, and component structure. The designs in `specification/design/` are the authoritative source of truth for visual implementation.

### Key Entities

- **Room**: A listening session identified by a unique room ID. Contains a queue of tracks, a currently-playing track with playback state (position, playing/paused), and a set of connected users. Rooms are public (accessible by anyone with the ID).
- **Track**: A piece of music sourced from a connector. Has a title, artist, album, album art, source (YouTube or SoundCloud), source identifier, and duration.
- **Queue**: An ordered list of tracks within a room. Supports additions, removals, and reordering. The first track in the queue is the next to play.
- **Connector**: A music source integration (YouTube or SoundCloud for MVP). Provides search functionality and audio streaming capability.
- **User Session**: A connected participant in a room. Not authenticated — identified only by connection. Has the ability to control playback, manage the queue, and search for tracks.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users joining an active room hear the currently-playing track within 2 seconds, synchronized to the same playback position as other listeners.
- **SC-002**: Track transitions between queued songs complete in 1 second or less for all users in the room.
- **SC-003**: Queue modifications (add, remove, reorder) are visible to all users in the room within 1 second of the action.
- **SC-004**: Playback control actions (pause, resume, skip) take effect for all users in the room within 1 second.
- **SC-005**: Search results from YouTube and SoundCloud are returned and displayed within 3 seconds of query submission.
- **SC-006**: Track playback failures are surfaced to all users in the room with a visible notification — zero silent failures.
- **SC-007**: The frontend implementation matches the provided Figma designs in layout, component sizing, spacing, and color scheme. Visual fidelity to the designs is validated through side-by-side comparison.
- **SC-008**: A room supports at least 10 concurrent users listening and interacting with the shared queue without degradation of sync quality or responsiveness.
