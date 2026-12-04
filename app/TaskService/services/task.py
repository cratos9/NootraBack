
import logging
from math import ceil
from uuid import UUID

from sqlalchemy.orm import Session

from models.task import Task
from repositories import task as repo
from schemas.task import (
    TaskCreate,
    TaskUpdate,
    TaskListResponse
)

logger = logging.getLogger(__name__)


# Create a new task
def create_task(
    db: Session,
    data: TaskCreate,
    user_id: UUID
) -> Task:

    try:
        task = repo.create(
            db=db,
            data=data,
            user_id=user_id
        )

        db.commit()
        db.refresh(task)

        logger.info("Task created: %s", task.id)

        return task

    except Exception:
        db.rollback()
        logger.exception("Error creating task")
        raise


# Get a task by ID
def get_task_by_id(
    db: Session,
    task_id: UUID,
    user_id: UUID
) -> Task | None:

    return repo.get_by_id(
        db=db,
        task_id=task_id,
        user_id=user_id
    )


# Get all tasks
def get_tasks(
    db: Session,
    user_id: UUID,
    page: int,
    page_size: int
) -> TaskListResponse:

    tasks, total_items = repo.get_all(
        db=db,
        user_id=user_id,
        page=page,
        page_size=page_size
    )

    return TaskListResponse(
        tasks=tasks,
        page=page,
        page_size=page_size,
        total_items=total_items,
        total_pages=ceil(total_items / page_size)
    )


# Update a task
def update_task(
    db: Session,
    task_id: UUID,
    user_id: UUID,
    data: TaskUpdate
) -> Task | None:

    try:
        task = repo.get_by_id(
            db=db,
            task_id=task_id,
            user_id=user_id
        )

        if task is None:
            return None

        updated_task = repo.update(
            db=db,
            task=task,
            data=data
        )

        db.commit()
        db.refresh(updated_task)

        return updated_task

    except Exception:
        db.rollback()
        logger.exception("Error updating task")
        raise


# Delete a task
def delete_task(
    db: Session,
    task_id: UUID,
    user_id: UUID
) -> bool:

    try:
        task = repo.get_by_id(
            db=db,
            task_id=task_id,
            user_id=user_id
        )

        if task is None:
            return False

        repo.delete(
            db=db,
            task=task
        )

        db.commit()

        return True

    except Exception:
        db.rollback()
        logger.exception("Error deleting task")
        raise


# Pin or unpin a task
def set_task_pinned(
    db: Session,
    task_id: UUID,
    user_id: UUID,
    is_pinned: bool
) -> Task | None:

    try:
        task = repo.get_by_id(
            db=db,
            task_id=task_id,
            user_id=user_id
        )

        if task is None:
            return None

        updated_task = repo.set_pinned(
            db=db,
            task=task,
            is_pinned=is_pinned
        )

        db.commit()
        db.refresh(updated_task)

        return updated_task

    except Exception:
        db.rollback()
        logger.exception("Error pinning task")
        raise
