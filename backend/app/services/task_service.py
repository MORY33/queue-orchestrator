import json
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.task import Task, TaskStatus

VALID_TASK_TYPES = {"wait", "echo", "compute_hash", "random_fail", "count_primes", "json_transform"}


async def list_tasks(db: AsyncSession, queue_id: uuid.UUID) -> list[Task]:
    result = await db.execute(
        select(Task).where(Task.queue_id == queue_id).order_by(Task.created_at.desc())
    )
    return list(result.scalars().all())


async def list_tasks_by_status(db: AsyncSession, queue_id: uuid.UUID, status: TaskStatus) -> list[Task]:
    result = await db.execute(
        select(Task).where(Task.queue_id == queue_id, Task.status == status).order_by(Task.created_at.asc())
    )
    return list(result.scalars().all())


async def get_task(db: AsyncSession, task_id: uuid.UUID) -> Task | None:
    return await db.get(Task, task_id)


async def create_task(db: AsyncSession, queue_id: uuid.UUID, task_type: str, payload: dict | None) -> Task:
    if task_type not in VALID_TASK_TYPES:
        raise ValueError(f"Invalid task type: {task_type}. Must be one of {VALID_TASK_TYPES}")

    task = Task(
        queue_id=queue_id,
        type=task_type,
        payload_json=json.dumps(payload) if payload else None,
        status=TaskStatus.PENDING,
    )
    db.add(task)
    await db.commit()
    await db.refresh(task)
    return task


async def update_task_status(
    db: AsyncSession, task_id: uuid.UUID, status: TaskStatus,
    result: str | None = None, error: str | None = None,
    celery_task_id: str | None = None,
) -> Task | None:
    task = await db.get(Task, task_id)
    if not task:
        return None
    task.status = status
    if result is not None:
        task.result_json = result
    if error is not None:
        task.error = error
    if celery_task_id is not None:
        task.celery_task_id = celery_task_id
    await db.commit()
    await db.refresh(task)
    return task


async def cancel_task(db: AsyncSession, task_id: uuid.UUID) -> Task | None:
    task = await db.get(Task, task_id)
    if not task:
        return None
    if task.status not in (TaskStatus.PENDING, TaskStatus.RUNNING):
        raise ValueError(f"Cannot cancel task with status {task.status}")
    task.status = TaskStatus.CANCELLED
    await db.commit()
    await db.refresh(task)
    return task


async def retry_task(db: AsyncSession, task_id: uuid.UUID) -> Task | None:
    task = await db.get(Task, task_id)
    if not task:
        return None
    if task.status not in (TaskStatus.FAILED, TaskStatus.CANCELLED):
        raise ValueError(f"Cannot retry task with status {task.status}")
    task.status = TaskStatus.PENDING
    task.result_json = None
    task.error = None
    task.celery_task_id = None
    await db.commit()
    await db.refresh(task)
    return task


async def restart_queue(db: AsyncSession, queue_id: uuid.UUID) -> list[Task]:
    """Reset ALL tasks in a queue back to PENDING."""
    result = await db.execute(
        select(Task).where(
            Task.queue_id == queue_id,
        ).order_by(Task.created_at.asc())
    )
    tasks = list(result.scalars().all())
    for task in tasks:
        task.status = TaskStatus.PENDING
        task.result_json = None
        task.error = None
        task.celery_task_id = None
    await db.commit()
    for task in tasks:
        await db.refresh(task)
    return tasks
