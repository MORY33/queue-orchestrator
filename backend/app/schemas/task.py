import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.task import TaskStatus


class TaskCreate(BaseModel):
    type: str
    payload: dict | None = None


class TaskRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    queue_id: uuid.UUID
    type: str
    payload_json: str | None = None
    status: TaskStatus
    result_json: str | None = None
    error: str | None = None
    celery_task_id: str | None = None
    created_at: datetime
