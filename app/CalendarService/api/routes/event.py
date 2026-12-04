from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.CalendarService.api.dependencies.auth import get_current_user
from app.CalendarService.database.session import get_db
from app.CalendarService.schemas.event import (
    EventCreate,
    EventUpdate,
    EventResponse,
    EventStatus,
    EventPriority,
)
from app.CalendarService.services import event as event_service


router = APIRouter(
    prefix="/calendar/events",
    tags=["Calendar Events"]
)


def normalize_datetime(value: datetime | None, field_name: str):
    """
    Validate timezone information and convert the datetime to UTC.
    """
    if value is None:
        return None

    if value.tzinfo is None or value.utcoffset() is None:
        raise HTTPException(
            status_code=422,
            detail=f"{field_name} must include timezone information"
        )

    return value.astimezone(timezone.utc)


# 1. Create event
@router.post("/", response_model=EventResponse, status_code=201)
def create_event_route(
    event_data: EventCreate,
    db: Session = Depends(get_db),
    current_user: UUID = Depends(get_current_user)
):
    return event_service.create_event(
        db=db,
        event_data=event_data.model_dump(),
        user_id=current_user
    )


# 2. Get all events with optional filters
@router.get("/", response_model=list[EventResponse])
def get_events_route(
    event_status: EventStatus | None = Query(default=None, alias="status"),
    priority: EventPriority | None = None,
    start_date_from: datetime | None = None,
    start_date_to: datetime | None = None,
    db: Session = Depends(get_db),
    current_user: UUID = Depends(get_current_user)
):
    start_date_from = normalize_datetime(
        start_date_from,
        "start_date_from"
    )

    start_date_to = normalize_datetime(
        start_date_to,
        "start_date_to"
    )

    if (
        start_date_from is not None
        and start_date_to is not None
        and start_date_to < start_date_from
    ):
        raise HTTPException(
            status_code=422,
            detail="start_date_to cannot precede start_date_from"
        )

    return event_service.get_events(
        db=db,
        user_id=current_user,
        status=event_status,
        priority=priority,
        start_date_from=start_date_from,
        start_date_to=start_date_to
    )


# 3. Get a specific event
@router.get("/{event_id}", response_model=EventResponse)
def get_event_route(
    event_id: UUID,
    db: Session = Depends(get_db),
    current_user: UUID = Depends(get_current_user)
):
    event = event_service.get_event(
        db=db,
        event_id=event_id,
        user_id=current_user
    )

    if event is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    return event


# 4. Update an event
@router.put("/{event_id}", response_model=EventResponse)
def update_event_route(
    event_id: UUID,
    event_data: EventUpdate,
    db: Session = Depends(get_db),
    current_user: UUID = Depends(get_current_user)
):
    try:
        event = event_service.update_event(
            db=db,
            event_id=event_id,
            user_id=current_user,
            event_data=event_data.model_dump(exclude_unset=True)
        )

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    if event is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    return event


# 5. Delete an event
@router.delete("/{event_id}")
def delete_event_route(
    event_id: UUID,
    db: Session = Depends(get_db),
    current_user: UUID = Depends(get_current_user)
):
    deleted = event_service.delete_event(
        db=db,
        event_id=event_id,
        user_id=current_user
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    return {"message": "Event deleted successfully"}


# 6. Complete an event
@router.patch("/{event_id}/complete", response_model=EventResponse)
def complete_event_route(
    event_id: UUID,
    db: Session = Depends(get_db),
    current_user: UUID = Depends(get_current_user)
):
    event = event_service.complete_event(
        db=db,
        event_id=event_id,
        user_id=current_user
    )

    if event is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    return event


# 7. Uncomplete an event
@router.patch("/{event_id}/uncomplete", response_model=EventResponse)
def uncomplete_event_route(
    event_id: UUID,
    db: Session = Depends(get_db),
    current_user: UUID = Depends(get_current_user)
):
    event = event_service.uncomplete_event(
        db=db,
        event_id=event_id,
        user_id=current_user
    )

    if event is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    return event
