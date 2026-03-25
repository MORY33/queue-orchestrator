"""
Integration tests for the Queue Manager API.
Uses an in-memory SQLite DB (via aiosqlite) — no real Postgres needed.
Celery dispatch is mocked in all tests that trigger it.
"""
import pytest
from unittest.mock import patch

from app.main import app


# ---------------------------------------------------------------------------
# Health
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_health(client):
    resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


# ---------------------------------------------------------------------------
# Queue CRUD
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_create_queue(client):
    resp = await client.post("/queues", json={"name": "my-queue"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "my-queue"
    assert "id" in data
    assert data["task_count"] == 0


@pytest.mark.asyncio
async def test_create_queue_duplicate_name(client):
    await client.post("/queues", json={"name": "dup"})
    resp = await client.post("/queues", json={"name": "dup"})
    assert resp.status_code in (400, 409, 500)  # DB unique constraint


@pytest.mark.asyncio
async def test_list_queues(client):
    await client.post("/queues", json={"name": "q1"})
    await client.post("/queues", json={"name": "q2"})
    resp = await client.get("/queues")
    assert resp.status_code == 200
    names = [q["name"] for q in resp.json()]
    assert "q1" in names and "q2" in names


@pytest.mark.asyncio
async def test_update_queue(client):
    resp = await client.post("/queues", json={"name": "old-name"})
    queue_id = resp.json()["id"]

    resp = await client.put(f"/queues/{queue_id}", json={"name": "new-name"})
    assert resp.status_code == 200
    assert resp.json()["name"] == "new-name"


@pytest.mark.asyncio
async def test_update_queue_not_found(client):
    resp = await client.put(
        "/queues/00000000-0000-0000-0000-000000000000",
        json={"name": "x"},
    )
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_delete_queue(client):
    resp = await client.post("/queues", json={"name": "to-delete"})
    queue_id = resp.json()["id"]

    resp = await client.delete(f"/queues/{queue_id}")
    assert resp.status_code == 204

    resp = await client.get(f"/queues/{queue_id}/tasks")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_delete_queue_not_found(client):
    resp = await client.delete("/queues/00000000-0000-0000-0000-000000000000")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_delete_queue_cascades_tasks(client):
    resp = await client.post("/queues", json={"name": "cascade-q"})
    queue_id = resp.json()["id"]
    await client.post(f"/queues/{queue_id}/tasks", json={"type": "echo", "payload": {"message": "hi"}})

    await client.delete(f"/queues/{queue_id}")

    # Queue is gone — tasks should also be gone (cascade)
    resp = await client.get(f"/queues/{queue_id}/tasks")
    assert resp.status_code == 404


# ---------------------------------------------------------------------------
# Task creation
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_create_task_all_types(client):
    resp = await client.post("/queues", json={"name": "all-types"})
    queue_id = resp.json()["id"]

    task_payloads = [
        {"type": "echo", "payload": {"message": "hello"}},
        {"type": "wait", "payload": {"seconds": 1}},
        {"type": "compute_hash", "payload": {"data": "abc"}},
        {"type": "random_fail", "payload": {"probability": 0.5}},
        {"type": "count_primes", "payload": {"n": 100}},
        {"type": "json_transform", "payload": {"data": {"a": 1}}},
    ]

    for body in task_payloads:
        resp = await client.post(f"/queues/{queue_id}/tasks", json=body)
        assert resp.status_code == 201, f"Failed for {body['type']}: {resp.text}"
        data = resp.json()
        assert data["status"] == "PENDING"
        assert data["type"] == body["type"]


@pytest.mark.asyncio
async def test_create_task_invalid_type(client):
    resp = await client.post("/queues", json={"name": "inv-type"})
    queue_id = resp.json()["id"]

    resp = await client.post(f"/queues/{queue_id}/tasks", json={"type": "nonexistent"})
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_create_task_queue_not_found(client):
    resp = await client.post(
        "/queues/00000000-0000-0000-0000-000000000000/tasks",
        json={"type": "echo"},
    )
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_task_stored_as_pending(client):
    resp = await client.post("/queues", json={"name": "pending-q"})
    queue_id = resp.json()["id"]

    resp = await client.post(
        f"/queues/{queue_id}/tasks",
        json={"type": "compute_hash", "payload": {"data": "test"}},
    )
    task_id = resp.json()["id"]

    resp = await client.get(f"/tasks/{task_id}")
    assert resp.status_code == 200
    assert resp.json()["status"] == "PENDING"


# ---------------------------------------------------------------------------
# Task list & queue task_count
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_list_tasks_in_queue(client):
    resp = await client.post("/queues", json={"name": "list-tasks"})
    queue_id = resp.json()["id"]

    for i in range(3):
        await client.post(
            f"/queues/{queue_id}/tasks",
            json={"type": "echo", "payload": {"message": str(i)}},
        )

    resp = await client.get(f"/queues/{queue_id}/tasks")
    assert resp.status_code == 200
    assert len(resp.json()) == 3


@pytest.mark.asyncio
async def test_queue_task_count(client):
    resp = await client.post("/queues", json={"name": "count-q"})
    queue_id = resp.json()["id"]

    await client.post(f"/queues/{queue_id}/tasks", json={"type": "echo"})
    await client.post(f"/queues/{queue_id}/tasks", json={"type": "echo"})

    resp = await client.get("/queues")
    q = next(q for q in resp.json() if q["id"] == queue_id)
    assert q["task_count"] == 2


# ---------------------------------------------------------------------------
# Start queue
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_start_queue_dispatches_pending(client):
    resp = await client.post("/queues", json={"name": "start-q"})
    queue_id = resp.json()["id"]

    await client.post(f"/queues/{queue_id}/tasks", json={"type": "echo"})
    await client.post(f"/queues/{queue_id}/tasks", json={"type": "echo"})

    with patch("app.api.queues.dispatch_task") as mock_dispatch:
        resp = await client.post(f"/queues/{queue_id}/start")
        assert resp.status_code == 200
        assert resp.json()["dispatched"] == 2
        assert mock_dispatch.call_count == 2


@pytest.mark.asyncio
async def test_start_queue_no_pending(client):
    resp = await client.post("/queues", json={"name": "empty-start"})
    queue_id = resp.json()["id"]

    with patch("app.api.queues.dispatch_task") as mock_dispatch:
        resp = await client.post(f"/queues/{queue_id}/start")
        assert resp.status_code == 200
        assert resp.json()["dispatched"] == 0
        mock_dispatch.assert_not_called()


# ---------------------------------------------------------------------------
# Cancel task
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_cancel_pending_task(client):
    resp = await client.post("/queues", json={"name": "cancel-q"})
    queue_id = resp.json()["id"]
    resp = await client.post(f"/queues/{queue_id}/tasks", json={"type": "wait", "payload": {"seconds": 10}})
    task_id = resp.json()["id"]

    resp = await client.post(f"/tasks/{task_id}/cancel")
    assert resp.status_code == 200
    assert resp.json()["status"] == "CANCELLED"


@pytest.mark.asyncio
async def test_cancel_completed_task_fails(client):
    from app.models.task import TaskStatus
    from app.services.task_service import update_task_status
    import uuid
    from app.core.database import get_db

    resp = await client.post("/queues", json={"name": "cancel-done"})
    queue_id = resp.json()["id"]
    resp = await client.post(f"/queues/{queue_id}/tasks", json={"type": "echo"})
    task_id = resp.json()["id"]

    # Manually set to COMPLETED via the API (simulate worker finishing)
    # We patch the DB directly through the service
    db_gen = app.dependency_overrides[get_db]()
    async for db in db_gen:
        await update_task_status(db, uuid.UUID(task_id), TaskStatus.COMPLETED, result='{"echo":""}')

    resp = await client.post(f"/tasks/{task_id}/cancel")
    assert resp.status_code == 409


# ---------------------------------------------------------------------------
# Retry task
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_retry_failed_task(client):
    from app.models.task import TaskStatus
    from app.services.task_service import update_task_status
    import uuid
    from app.core.database import get_db

    resp = await client.post("/queues", json={"name": "retry-q"})
    queue_id = resp.json()["id"]
    resp = await client.post(f"/queues/{queue_id}/tasks", json={"type": "random_fail"})
    task_id = resp.json()["id"]

    db_gen = app.dependency_overrides[get_db]()
    async for db in db_gen:
        await update_task_status(db, uuid.UUID(task_id), TaskStatus.FAILED, error="boom")

    resp = await client.post(f"/tasks/{task_id}/retry")
    assert resp.status_code == 200
    assert resp.json()["status"] == "PENDING"
    assert resp.json()["error"] is None


@pytest.mark.asyncio
async def test_retry_pending_task_fails(client):
    resp = await client.post("/queues", json={"name": "retry-pending"})
    queue_id = resp.json()["id"]
    resp = await client.post(f"/queues/{queue_id}/tasks", json={"type": "echo"})
    task_id = resp.json()["id"]

    resp = await client.post(f"/tasks/{task_id}/retry")
    assert resp.status_code == 409


# ---------------------------------------------------------------------------
# Restart queue
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_restart_queue_resets_all_tasks(client):
    from app.models.task import TaskStatus
    from app.services.task_service import update_task_status
    import uuid
    from app.core.database import get_db

    resp = await client.post("/queues", json={"name": "restart-q"})
    queue_id = resp.json()["id"]

    resp1 = await client.post(f"/queues/{queue_id}/tasks", json={"type": "echo"})
    resp2 = await client.post(f"/queues/{queue_id}/tasks", json={"type": "echo"})
    resp3 = await client.post(f"/queues/{queue_id}/tasks", json={"type": "echo"})
    resp4 = await client.post(f"/queues/{queue_id}/tasks", json={"type": "echo"})
    id1, id2, id3, id4 = resp1.json()["id"], resp2.json()["id"], resp3.json()["id"], resp4.json()["id"]

    db_gen = app.dependency_overrides[get_db]()
    async for db in db_gen:
        await update_task_status(db, uuid.UUID(id1), TaskStatus.FAILED, error="err")
        await update_task_status(db, uuid.UUID(id2), TaskStatus.CANCELLED)
        await update_task_status(db, uuid.UUID(id3), TaskStatus.COMPLETED, result="{}")
        await update_task_status(db, uuid.UUID(id4), TaskStatus.RUNNING, celery_task_id="celery-abc-123")

    with patch("app.api.queues.dispatch_task") as mock_dispatch, \
         patch("app.api.queues.revoke_task") as mock_revoke:
        resp = await client.post(f"/queues/{queue_id}/restart")
        assert resp.status_code == 200
        assert resp.json()["restarted"] == 4  # FAILED + CANCELLED + COMPLETED + RUNNING
        assert mock_dispatch.call_count == 4
        # revoke called for the RUNNING task that had a celery_task_id
        mock_revoke.assert_called_once_with("celery-abc-123")

    # Verify all statuses reset to PENDING
    tasks = {t["id"]: t for t in (await client.get(f"/queues/{queue_id}/tasks")).json()}
    assert tasks[id1]["status"] == "PENDING"
    assert tasks[id2]["status"] == "PENDING"
    assert tasks[id3]["status"] == "PENDING"
    assert tasks[id4]["status"] == "PENDING"


@pytest.mark.asyncio
async def test_restart_queue_not_found(client):
    resp = await client.post("/queues/00000000-0000-0000-0000-000000000000/restart")
    assert resp.status_code == 404


# ---------------------------------------------------------------------------
# Delete queue with running tasks
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_delete_queue_blocked_when_running(client):
    from app.models.task import TaskStatus
    from app.services.task_service import update_task_status
    import uuid
    from app.core.database import get_db

    resp = await client.post("/queues", json={"name": "running-q"})
    queue_id = resp.json()["id"]
    resp = await client.post(f"/queues/{queue_id}/tasks", json={"type": "wait"})
    task_id = resp.json()["id"]

    db_gen = app.dependency_overrides[get_db]()
    async for db in db_gen:
        await update_task_status(db, uuid.UUID(task_id), TaskStatus.RUNNING)

    resp = await client.delete(f"/queues/{queue_id}")
    assert resp.status_code == 409
