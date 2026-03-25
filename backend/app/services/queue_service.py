import uuid

from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.queue import Queue
from app.models.task import Task, TaskStatus


async def list_queues(db: AsyncSession) -> list[dict]:
    stmt = (
        select(Queue, func.count(Task.id).label("task_count"))
        .outerjoin(Task, Queue.id == Task.queue_id)
        .group_by(Queue.id)
        .order_by(Queue.created_at.desc())
    )
    result = await db.execute(stmt)
    rows = result.all()
    out = []
    for queue, task_count in rows:
        out.append({
            "id": queue.id,
            "name": queue.name,
            "created_at": queue.created_at,
            "task_count": task_count,
        })
    return out


async def create_queue(db: AsyncSession, name: str) -> Queue:
    queue = Queue(name=name)
    db.add(queue)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise ValueError(f"Queue with name '{name}' already exists")
    await db.refresh(queue)
    return queue


async def get_queue(db: AsyncSession, queue_id: uuid.UUID) -> Queue | None:
    return await db.get(Queue, queue_id)


async def update_queue(db: AsyncSession, queue_id: uuid.UUID, name: str) -> Queue | None:
    queue = await db.get(Queue, queue_id)
    if not queue:
        return None
    queue.name = name
    await db.commit()
    await db.refresh(queue)
    return queue


async def delete_queue(db: AsyncSession, queue_id: uuid.UUID) -> bool:
    queue = await db.get(Queue, queue_id)
    if not queue:
        return False

    running = await db.execute(
        select(func.count()).where(Task.queue_id == queue_id, Task.status == TaskStatus.RUNNING)
    )
    if running.scalar() > 0:
        raise ValueError("Cannot delete queue with running tasks")

    await db.delete(queue)
    await db.commit()
    return True
