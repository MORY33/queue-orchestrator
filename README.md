# Queue Manager

A full-stack queue management system with asynchronous background task processing.

## Tech Stack

- **Frontend:** React 19 + TypeScript + Vite + TailwindCSS + TanStack Query
- **Backend:** Python 3.12 + FastAPI + Pydantic V2
- **Database:** PostgreSQL + SQLAlchemy 2.0 (async)
- **Workers:** Celery + Redis
- **Infrastructure:** Docker + Docker Compose

## Quick Start

**Requirements:** Docker & Docker Compose

```bash
docker-compose up --build
```

Services:
- **Frontend:** http://localhost:5173
- **API (Swagger):** http://localhost:8000/docs
- **API:** http://localhost:8000

## Features

- Create, edit, and delete task queues
- Submit tasks of various types with custom parameters
- Real-time status polling (auto-refresh every 3s)
- Cancel running/pending tasks
- Retry failed/cancelled tasks
- Cascade delete protection for queues with running tasks

### Task Types

| Type | Description | Parameters |
|------|-------------|------------|
| `wait` | Sleep for N seconds | `seconds: number` |
| `echo` | Return input string | `message: string` |
| `compute_hash` | SHA-256 hash | `data: string` |
| `random_fail` | Random success/failure | `probability: float` |
| `count_primes` | Count primes up to N | `n: number` |
| `json_transform` | Uppercase dict keys | `data: object` |

## Architecture

```
┌──────────┐     ┌──────────┐     ┌───────┐
│ Frontend │────▶│ FastAPI  │────▶│  DB   │
│  (React) │     │   API    │     │(Postgres)│
└──────────┘     └────┬─────┘     └───────┘
                      │                ▲
                      ▼                │
                 ┌─────────┐    ┌──────┴──┐
                 │  Redis  │───▶│ Celery  │
                 │ (broker)│    │ Worker  │
                 └─────────┘    └─────────┘
```

- **API** receives task requests, persists to DB, dispatches to Celery via Redis
- **Worker** picks up tasks, updates DB status (RUNNING → COMPLETED/FAILED)
- **Frontend** polls API every 3s via TanStack Query for live status updates

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/queues` | List all queues |
| POST | `/queues` | Create queue |
| PUT | `/queues/{id}` | Update queue name |
| DELETE | `/queues/{id}` | Delete queue (blocked if has RUNNING tasks) |
| GET | `/queues/{id}/tasks` | List tasks in queue |
| POST | `/queues/{id}/tasks` | Create and enqueue task |
| GET | `/tasks/{id}` | Get task details |
| POST | `/tasks/{id}/cancel` | Cancel task |
| POST | `/tasks/{id}/retry` | Retry failed/cancelled task |

## Running Tests

```bash
# Inside the backend container
docker-compose exec api pytest -v

# Or locally with a virtual environment
cd backend
pip install -r requirements.txt
pytest -v
```

## Design Decisions

1. **Auto-create tables on startup** via SQLAlchemy `create_all` in lifespan — simpler for a demo than running migrations manually. Alembic is configured for production use.
2. **Sync SQLAlchemy in Celery workers** — Celery tasks are synchronous, so workers use a sync engine to update task status directly.
3. **Polling over WebSockets** — TanStack Query with 3s refetchInterval is simpler and sufficient for this use case. WebSockets would be better at scale.
4. **Cascade delete with guard** — Queues with RUNNING tasks cannot be deleted (409 Conflict). Otherwise, cascade delete removes all tasks.
5. **Task types as functions** — Each task type is a simple function mapped in a dict, making it easy to add new types.

## What to Improve With More Time

- WebSocket/SSE for real-time task status updates instead of polling
- Task priority and ordering within queues
- Pagination for task lists
- Rate limiting on API endpoints
- E2E tests with Playwright
- Task progress reporting (percentage)
- Queue statistics dashboard (success rate, avg duration)
- Authentication and authorization
- Dead letter queue for permanently failed tasks
