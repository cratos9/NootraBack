
from uuid import UUID

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from models.task import Task
from schemas.task import TaskCreate, TaskUpdate


# Create a new task
def create(
    db: Session,
    data: TaskCreate,
    user_id: UUID
) -> Task:

    task = Task(
        user_id=user_id,
        **data.model_dump()
    )

    db.add(task)
    db.flush()

    return task


# Get a task by ID
def get_by_id(
    db: Session,
    task_id: UUID,
    user_id: UUID
) -> Task | None:

    statement = select(Task).where(
        Task.id == task_id,
        Task.user_id == user_id
    )

    return db.scalar(statement)


# Get all tasks with pagination
def get_all(
    db: Session,
    user_id: UUID,
    page: int,
    page_size: int
) -> tuple[list[Task], int]:

    total_items = db.scalar(
        select(func.count())
        .select_from(Task)
        .where(Task.user_id == user_id)
    ) or 0

    statement = (
        select(Task)
        .where(Task.user_id == user_id)
        .order_by(
            Task.is_pinned.desc(),
            Task.created_at.desc(),
            Task.id.desc()
        )
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    tasks = list(db.scalars(statement).all())

    return tasks, total_items


# Update an existing task
def update(
    db: Session,
    task: Task,
    data: TaskUpdate
) -> Task:

    update_data = data.model_dump(
        exclude_unset=True
    )

    if "title" in update_data and update_data["title"] is None:
        raise ValueError("Task title cannot be null")

    for field, value in update_data.items():
        setattr(task, field, value)

    db.flush()

    return task


# Delete a task
def delete(
    db: Session,
    task: Task
) -> None:

    db.delete(task)
    db.flush()


# Pin or unpin a task
def set_pinned(
    db: Session,
    task: Task,
    is_pinned: bool
) -> Task:

    task.is_pinned = is_pinned

    db.flush()

    return task
