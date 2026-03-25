import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class QueueCreate(BaseModel):
    name: str


class QueueUpdate(BaseModel):
    name: str


class QueueRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    created_at: datetime
    task_count: int = 0
