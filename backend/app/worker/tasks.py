import hashlib
import json
import math
import random
import time
import uuid

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models import Task, TaskStatus  # imports both Queue and Task via models/__init__
from app.worker.celery_app import celery

sync_engine = create_engine(settings.DATABASE_URL_SYNC)


def _update_task(task_id: str, status: TaskStatus, result: str | None = None,
                 error: str | None = None, celery_task_id: str | None = None):
    with Session(sync_engine) as session:
        task = session.get(Task, uuid.UUID(task_id))
        if task:
            task.status = status
            if result is not None:
                task.result_json = result
            if error is not None:
                task.error = error
            if celery_task_id is not None:
                task.celery_task_id = celery_task_id
            session.commit()


def task_wait(payload: dict) -> str:
    seconds = payload.get("seconds", 5)
    time.sleep(seconds)
    return json.dumps({"slept_for": seconds})


def task_echo(payload: dict) -> str:
    message = payload.get("message", "")
    return json.dumps({"echo": message})


def task_compute_hash(payload: dict) -> str:
    data = payload.get("data", "")
    h = hashlib.sha256(data.encode()).hexdigest()
    return json.dumps({"hash": h, "algorithm": "sha256"})


def task_random_fail(payload: dict) -> str:
    probability = payload.get("probability", 0.5)
    if random.random() < probability:
        raise RuntimeError(f"Random failure (probability={probability})")
    return json.dumps({"success": True, "probability": probability})


def task_count_primes(payload: dict) -> str:
    n = payload.get("n", 1000)
    count = 0
    for num in range(2, n + 1):
        is_prime = True
        for i in range(2, int(math.sqrt(num)) + 1):
            if num % i == 0:
                is_prime = False
                break
        if is_prime:
            count += 1
    return json.dumps({"primes_up_to": n, "count": count})


def task_json_transform(payload: dict) -> str:
    data = payload.get("data", {})
    transformed = {k.upper(): v for k, v in data.items()}
    return json.dumps({"original_keys": list(data.keys()), "transformed": transformed})


TASK_HANDLERS = {
    "wait": task_wait,
    "echo": task_echo,
    "compute_hash": task_compute_hash,
    "random_fail": task_random_fail,
    "count_primes": task_count_primes,
    "json_transform": task_json_transform,
}


@celery.task(name="app.worker.tasks.run_task", bind=True)
def run_task(self, task_id: str, task_type: str, payload: dict | None):
    _update_task(task_id, TaskStatus.RUNNING, celery_task_id=self.request.id)

    handler = TASK_HANDLERS.get(task_type)
    if not handler:
        _update_task(task_id, TaskStatus.FAILED, error=f"Unknown task type: {task_type}")
        return

    try:
        result = handler(payload or {})
        _update_task(task_id, TaskStatus.COMPLETED, result=result)
    except Exception as e:
        _update_task(task_id, TaskStatus.FAILED, error=str(e))
