
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    status
)

from sqlalchemy.orm import Session

from database.session import get_db
from api.dependencies.auth import get_current_user

from schemas.task import (
    TaskCreate,
    TaskUpdate,
    TaskPinUpdate,
    TaskResponse,
    TaskListResponse
)

from services import task as task_service


router = APIRouter(
    prefix="/tasks",
    tags=["Tasks"]
)


# Create a new task
@router.post(
    "",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED
)
def create_task(
    data: TaskCreate,
    db: Session = Depends(get_db),
    current_user: UUID = Depends(get_current_user)
):
    return task_service.create_task(
        db=db,
        data=data,
        user_id=current_user
    )


# Get all tasks
@router.get(
    "",
    response_model=TaskListResponse
)
def get_tasks(
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: UUID = Depends(get_current_user)
):
    return task_service.get_tasks(
        db=db,
        user_id=current_user,
        page=page,
        page_size=page_size
    )


# Get a task by ID
@router.get(
    "/{task_id}",
    response_model=TaskResponse
)
def get_task_by_id(
    task_id: UUID,
    db: Session = Depends(get_db),
    current_user: UUID = Depends(get_current_user)
):
    task = task_service.get_task_by_id(
        db=db,
        task_id=task_id,
        user_id=current_user
    )

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    return task


# Pin or unpin a task
@router.patch(
    "/{task_id}/pin",
    response_model=TaskResponse
)
def set_task_pinned(
    task_id: UUID,
    data: TaskPinUpdate,
    db: Session = Depends(get_db),
    current_user: UUID = Depends(get_current_user)
):
    task = task_service.set_task_pinned(
        db=db,
        task_id=task_id,
        user_id=current_user,
        is_pinned=data.is_pinned
    )

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    return task


# Update an existing task
@router.patch(
    "/{task_id}",
    response_model=TaskResponse
)
def update_task(
    task_id: UUID,
    data: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: UUID = Depends(get_current_user)
):
    if (
        "title" in data.model_fields_set
        and data.title is None
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Task title cannot be null"
        )

    task = task_service.update_task(
        db=db,
        task_id=task_id,
        user_id=current_user,
        data=data
    )

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    return task


# Delete a task
@router.delete(
    "/{task_id}",
    response_model=bool
)
def delete_task(
    task_id: UUID,
    db: Session = Depends(get_db),
    current_user: UUID = Depends(get_current_user)
):
    deleted = task_service.delete_task(
        db=db,
        task_id=task_id,
        user_id=current_user
    )

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    return True
