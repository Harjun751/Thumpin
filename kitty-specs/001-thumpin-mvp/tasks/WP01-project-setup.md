---
work_package_id: WP01
title: Project Setup & Docker Infrastructure
lane: "done"
dependencies: []
base_branch: main
base_commit: 7d4e1b0abff122b7ff16f1e7d5734f8eb775577f
created_at: '2026-03-27T02:53:47.976653+00:00'
subtasks:
- T001
- T002
- T003
- T004
- T005
- T006
phase: Phase 0 - Setup
assignee: ''
agent: "claude-opus-4-6"
shell_pid: "65545"
review_status: "approved"
reviewed_by: "Harjun751"
history:
- timestamp: '2026-03-27T02:41:36Z'
  lane: planned
  agent: system
  shell_pid: ''
  action: Prompt generated via /spec-kitty.tasks
requirement_refs:
- FR-017
- FR-019
---

# Work Package Prompt: WP01 – Project Setup & Docker Infrastructure

## ⚠️ IMPORTANT: Review Feedback Status

**Read this first if you are implementing this task!**

- **Has review feedback?**: Check the `review_status` field above. If it says `has_feedback`, scroll to the **Review Feedback** section immediately.
- **You must address all feedback** before your work is complete.
- **Mark as acknowledged**: When you understand the feedback and begin addressing it, update `review_status: acknowledged` in the frontmatter.

---

## Review Feedback

*[This section is empty initially. Reviewers will populate it if the work is returned from review.]*

---

## Markdown Formatting
Wrap HTML/XML tags in backticks: `<div>`, `<script>`
Use language identifiers in code blocks: ```python, ```bash

---

## Objectives & Success Criteria

- Create a monorepo with `backend/` (Python/FastAPI) and `frontend/` (Vue 3/Vite) directories
- Both services start and respond: backend on `/api/health`, frontend serves the Vue app
- `docker compose up` builds and runs both containers; nginx proxies `/api` and `/ws` to backend
- Logging is configured to output to both console and file
- **Implementation command**: `spec-kitty implement WP01`

## Context & Constraints

- **Architecture spec**: Monorepo structure, Docker with individual Dockerfiles + compose, logging to console and file
- **Plan**: `kitty-specs/001-thumpin-mvp/plan.md` — see Project Structure section for exact directory layout
- **Contracts**: `kitty-specs/001-thumpin-mvp/contracts/api.md` — REST + WebSocket API shapes
- **Design reference**: `specification/design/` — Figma component PNGs and JSON for frontend styling

## Subtasks & Detailed Guidance

### Subtask T001 – Create monorepo directory structure

- **Purpose**: Establish the directory skeleton per the implementation plan.
- **Steps**:
  1. Create top-level directories:
     ```
     backend/
     backend/app/
     backend/app/models/
     backend/app/services/
     backend/app/connectors/
     backend/app/connectors/youtube/
     backend/app/connectors/soundcloud/
     backend/app/api/
     backend/tests/
     frontend/
     frontend/src/
     frontend/src/components/
     frontend/src/pages/
     frontend/src/composables/
     frontend/src/services/
     frontend/src/router/
     frontend/tests/
     ```
  2. Add `__init__.py` files in all Python packages.
  3. Create a root `.gitignore` covering Python (`__pycache__/`, `*.pyc`, `.venv/`, `logs/`) and Node (`node_modules/`, `dist/`).
- **Files**: Directory structure as above, `.gitignore` at project root
- **Parallel?**: No — prerequisite for all other subtasks

### Subtask T002 – Initialize FastAPI backend

- **Purpose**: Set up a working FastAPI application with uvicorn, CORS, and a health endpoint.
- **Steps**:
  1. Create `backend/requirements.txt`:
     ```
     fastapi>=0.109.0
     uvicorn[standard]>=0.27.0
     pydantic>=2.0
     yt-dlp>=2024.1.0
     ```
  2. Create `backend/app/main.py`:
     - Import FastAPI, create app instance
     - Add CORS middleware allowing all origins (MVP — tighten later)
     - Add a `GET /api/health` endpoint returning `{"status": "ok"}`
     - Configure lifespan or startup event for initialization
  3. Create `backend/app/logging_config.py`:
     - Configure Python logging with two handlers: `StreamHandler` (console) and `FileHandler` (logs to `backend/logs/app.log`)
     - Use JSON or structured format for log entries
     - Set log level from environment variable `LOG_LEVEL` (default `INFO`)
     - Create the logger factory function that other modules will import
  4. Import and apply logging config in `main.py`
- **Files**: `backend/requirements.txt`, `backend/app/main.py`, `backend/app/logging_config.py`
- **Parallel?**: No — T003 can proceed alongside this
- **Notes**: Use `uvicorn backend.app.main:app --reload` for local dev

### Subtask T003 – Initialize Vue 3 frontend

- **Purpose**: Bootstrap the Vue 3 application with Vite, TypeScript, and Vue Router.
- **Steps**:
  1. Initialize Vue project in `frontend/`:
     - `package.json` with Vue 3, Vite, TypeScript, Vue Router dependencies
     - `vite.config.ts` with dev server proxy for `/api` → `http://localhost:8000`
     - `tsconfig.json` for TypeScript configuration
  2. Create `frontend/src/main.ts`:
     - Create Vue app, install router, mount to `#app`
  3. Create `frontend/src/App.vue`:
     - Simple `<router-view />` wrapper
  4. Create `frontend/src/router/index.ts`:
     - Define placeholder routes: `/` (Welcome), `/room/:id` (MusicRoom)
     - Create placeholder page components that render route name
  5. Create placeholder pages:
     - `frontend/src/pages/WelcomePage.vue` — renders "Welcome Page" text
     - `frontend/src/pages/MusicRoom.vue` — renders "Music Room: {{ $route.params.id }}" text
  6. Add Google Fonts import for Sarpanch (weight 900) and Inter (weight 400) in `frontend/index.html` or global CSS
  7. Create `frontend/src/assets/` directory for static assets (logos, source icons)
- **Files**: `frontend/package.json`, `frontend/vite.config.ts`, `frontend/tsconfig.json`, `frontend/src/main.ts`, `frontend/src/App.vue`, `frontend/src/router/index.ts`, `frontend/src/pages/WelcomePage.vue`, `frontend/src/pages/MusicRoom.vue`, `frontend/index.html`
- **Parallel?**: Yes — can proceed alongside T002
- **Notes**: Use `npm run dev` for local development with HMR

### Subtask T004 – Create backend Dockerfile

- **Purpose**: Containerize the FastAPI backend.
- **Steps**:
  1. Create `backend/Dockerfile`:
     ```dockerfile
     FROM python:3.11-slim
     WORKDIR /app
     COPY requirements.txt .
     RUN pip install --no-cache-dir -r requirements.txt
     COPY . .
     RUN mkdir -p /app/logs
     EXPOSE 8000
     CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
     ```
  2. Create `backend/.dockerignore` (exclude `__pycache__/`, `.venv/`, `tests/`, `logs/`)
- **Files**: `backend/Dockerfile`, `backend/.dockerignore`
- **Parallel?**: Yes — independent of T005

### Subtask T005 – Create frontend Dockerfile

- **Purpose**: Build Vue app to static files and serve with nginx.
- **Steps**:
  1. Create `frontend/Dockerfile` (multi-stage build):
     ```dockerfile
     # Build stage
     FROM node:20-alpine AS build
     WORKDIR /app
     COPY package*.json ./
     RUN npm ci
     COPY . .
     RUN npm run build

     # Serve stage
     FROM nginx:alpine
     COPY --from=build /app/dist /usr/share/nginx/html
     COPY nginx.conf /etc/nginx/conf.d/default.conf
     EXPOSE 80
     ```
  2. Create `frontend/nginx.conf`:
     - Serve static files from `/usr/share/nginx/html`
     - Proxy `/api` to backend service: `proxy_pass http://backend:8000;`
     - Proxy `/ws` to backend with WebSocket upgrade headers:
       ```nginx
       location /ws {
           proxy_pass http://backend:8000;
           proxy_http_version 1.1;
           proxy_set_header Upgrade $http_upgrade;
           proxy_set_header Connection "upgrade";
           proxy_set_header Host $host;
       }
       ```
     - SPA fallback: `try_files $uri $uri/ /index.html;`
  3. Create `frontend/.dockerignore` (exclude `node_modules/`, `dist/`)
- **Files**: `frontend/Dockerfile`, `frontend/nginx.conf`, `frontend/.dockerignore`
- **Parallel?**: Yes — independent of T004

### Subtask T006 – Create docker-compose.yml

- **Purpose**: Orchestrate frontend and backend services.
- **Steps**:
  1. Create `docker-compose.yml` at project root:
     ```yaml
     services:
       backend:
         build: ./backend
         ports:
           - "8000:8000"
         volumes:
           - backend-logs:/app/logs
         environment:
           - LOG_LEVEL=INFO

       frontend:
         build: ./frontend
         ports:
           - "80:80"
         depends_on:
           - backend

     volumes:
       backend-logs:
     ```
  2. Verify with `docker compose up --build` — both services start, frontend proxies to backend
  3. Test: `curl http://localhost/api/health` returns `{"status": "ok"}`
- **Files**: `docker-compose.yml` (project root)
- **Parallel?**: No — depends on T004, T005
- **Notes**: For local development without Docker, run backend and frontend separately; the Vite dev proxy handles `/api` routing

## Risks & Mitigations

- **yt-dlp version**: Pin to a specific version in requirements.txt to avoid breaking changes from upstream
- **Nginx WebSocket proxy**: Must include `Upgrade` and `Connection` headers for `/ws` path — omitting these silently breaks WebSocket connections
- **Port conflicts**: Default ports 80 and 8000; document how to change in compose override

## Review Guidance

- Verify `docker compose up --build` succeeds without errors
- Verify `curl http://localhost/api/health` returns `{"status": "ok"}`
- Verify frontend loads at `http://localhost` (should show placeholder text)
- Verify logging produces output to both console and `backend/logs/app.log`
- Verify directory structure matches the plan

## Activity Log

- 2026-03-27T02:41:36Z – system – lane=planned – Prompt created.
- 2026-03-27T02:53:48Z – claude-opus-4-6 – shell_pid=61388 – lane=doing – Assigned agent via workflow command
- 2026-03-27T02:56:53Z – claude-opus-4-6 – shell_pid=61388 – lane=for_review – Ready for review: monorepo skeleton, FastAPI + Vue 3 setup, Docker infrastructure, nginx WebSocket proxy, logging to console+file
- 2026-03-27T03:34:38Z – claude-opus-4-6 – shell_pid=65545 – lane=doing – Started review via workflow command
- 2026-03-27T03:35:27Z – claude-opus-4-6 – shell_pid=65545 – lane=done – Review passed: clean monorepo scaffold, FastAPI + Vue 3 + Docker all correct. nginx WebSocket proxy properly configured. Logging to console+file working. Minor: consider pinning yt-dlp version in requirements.txt before production.
