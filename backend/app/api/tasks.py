import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.task import TaskRead
from app.services import task_service
from app.worker.celery_app import revoke_task

router = APIRouter()


@router.get("/{task_id}", response_model=TaskRead)
async def get_task(task_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    task = await task_service.get_task(db, task_id)
    if not task:
        raise HTTPException(404, "Task not found")
    return task


@router.post("/{task_id}/cancel", response_model=TaskRead)
async def cancel_task(task_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    try:
        task = await task_service.cancel_task(db, task_id)
    except ValueError as e:
        raise HTTPException(409, str(e))
    if not task:
        raise HTTPException(404, "Task not found")

    if task.celery_task_id:
        revoke_task(task.celery_task_id)
    return task


@router.post("/{task_id}/retry", response_model=TaskRead)
async def retry_task(task_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    try:
        task = await task_service.retry_task(db, task_id)
    except ValueError as e:
        raise HTTPException(409, str(e))
    if not task:
        raise HTTPException(404, "Task not found")
    return task
