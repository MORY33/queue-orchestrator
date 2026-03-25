import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.task import TaskStatus
from app.schemas.queue import QueueCreate, QueueRead, QueueUpdate
from app.schemas.task import TaskCreate, TaskRead
from app.services import queue_service, task_service
from app.worker.celery_app import dispatch_task, revoke_task

router = APIRouter()


@router.get("", response_model=list[QueueRead])
async def get_queues(db: AsyncSession = Depends(get_db)):
    rows = await queue_service.list_queues(db)
    return rows


@router.post("", response_model=QueueRead, status_code=201)
async def create_queue(data: QueueCreate, db: AsyncSession = Depends(get_db)):
    try:
        queue = await queue_service.create_queue(db, data.name)
    except ValueError as e:
        raise HTTPException(409, str(e))
    return {**queue.__dict__, "task_count": 0}


@router.put("/{queue_id}", response_model=QueueRead)
async def update_queue(queue_id: uuid.UUID, data: QueueUpdate, db: AsyncSession = Depends(get_db)):
    queue = await queue_service.update_queue(db, queue_id, data.name)
    if not queue:
        raise HTTPException(404, "Queue not found")
    return {**queue.__dict__, "task_count": 0}


@router.delete("/{queue_id}", status_code=204)
async def delete_queue(queue_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    try:
        deleted = await queue_service.delete_queue(db, queue_id)
    except ValueError as e:
        raise HTTPException(409, str(e))
    if not deleted:
        raise HTTPException(404, "Queue not found")


@router.get("/{queue_id}/tasks", response_model=list[TaskRead])
async def get_queue_tasks(queue_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    queue = await queue_service.get_queue(db, queue_id)
    if not queue:
        raise HTTPException(404, "Queue not found")
    return await task_service.list_tasks(db, queue_id)


@router.post("/{queue_id}/tasks", response_model=TaskRead, status_code=201)
async def create_task(queue_id: uuid.UUID, data: TaskCreate, db: AsyncSession = Depends(get_db)):
    queue = await queue_service.get_queue(db, queue_id)
    if not queue:
        raise HTTPException(404, "Queue not found")
    try:
        task = await task_service.create_task(db, queue_id, data.type, data.payload)
    except ValueError as e:
        raise HTTPException(400, str(e))
    return task


@router.post("/{queue_id}/start")
async def start_queue(queue_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    queue = await queue_service.get_queue(db, queue_id)
    if not queue:
        raise HTTPException(404, "Queue not found")
    pending = await task_service.list_tasks_by_status(db, queue_id, TaskStatus.PENDING)
    for task in pending:
        import json
        payload = json.loads(task.payload_json) if task.payload_json else None
        dispatch_task(str(task.id), task.type, payload)
    return {"dispatched": len(pending)}


@router.post("/{queue_id}/restart")
async def restart_queue(queue_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Reset ALL tasks to PENDING and re-dispatch them."""
    queue = await queue_service.get_queue(db, queue_id)
    if not queue:
        raise HTTPException(404, "Queue not found")
    # Revoke any currently dispatched/running tasks before resetting
    all_tasks = await task_service.list_tasks(db, queue_id)
    for task in all_tasks:
        if task.celery_task_id:
            revoke_task(task.celery_task_id)
    tasks = await task_service.restart_queue(db, queue_id)
    import json
    for task in tasks:
        payload = json.loads(task.payload_json) if task.payload_json else None
        dispatch_task(str(task.id), task.type, payload)
    return {"restarted": len(tasks)}
