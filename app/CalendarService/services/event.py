from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.orm import Session

from app.CalendarService.models.event import Event
from app.CalendarService.repositories import event as event_repository
from app.CalendarService.schemas.event import EventResponse


def _get_event_status(event: Event) -> str:
    """
    Calculate the event status without storing it in the database.
    Completed events always take priority over expired events.
    """
    if event.is_completed:
        return "completed"

    now = datetime.now(timezone.utc)

    if event.end_datetime < now:
        return "expired"

    return "pending"


def _build_event_response(event: Event) -> EventResponse:
    """
    Convert an Event model into an EventResponse,
    including its calculated status.
    """
    event_data = {
        column.name: getattr(event, column.name)
        for column in Event.__table__.columns
    }

    event_data["status"] = _get_event_status(event)

    return EventResponse.model_validate(event_data)


def create_event(
    db: Session,
    event_data: dict,
    user_id: UUID
) -> EventResponse:
    try:
        event = event_repository.create(db, event_data, user_id)

        db.commit()
        db.refresh(event)

        return _build_event_response(event)

    except Exception:
        db.rollback()
        raise


def get_events(
    db: Session,
    user_id: UUID,
    status: str | None = None,
    priority: str | None = None,
    start_date_from: datetime | None = None,
    start_date_to: datetime | None = None
) -> list[EventResponse]:

    events = event_repository.get_all(
        db=db,
        user_id=user_id,
        status=status,
        priority=priority,
        start_date_from=start_date_from,
        start_date_to=start_date_to
    )

    return [_build_event_response(event) for event in events]


def get_event(
    db: Session,
    event_id: UUID,
    user_id: UUID
) -> EventResponse | None:

    event = event_repository.get_by_id(
        db=db,
        event_id=event_id,
        user_id=user_id
    )

    if event is None:
        return None

    return _build_event_response(event)


def update_event(
    db: Session,
    event_id: UUID,
    user_id: UUID,
    event_data: dict
) -> EventResponse | None:

    event = event_repository.get_by_id(
        db=db,
        event_id=event_id,
        user_id=user_id
    )

    if event is None:
        return None

    # These fields cannot be explicitly set to None.
    required_fields = (
        "title",
        "priority",
        "color",
        "start_datetime",
        "end_datetime",
        "all_day"
    )

    for field in required_fields:
        if field in event_data and event_data[field] is None:
            raise ValueError(f"{field} cannot be null")

    # Validate the complete date range, including unchanged dates.
    new_start = event_data.get(
        "start_datetime",
        event.start_datetime
    )

    new_end = event_data.get(
        "end_datetime",
        event.end_datetime
    )

    if new_end < new_start:
        raise ValueError("End datetime cannot precede start datetime")

    try:
        event = event_repository.update(
            db=db,
            event=event,
            event_data=event_data
        )

        db.commit()
        db.refresh(event)

        return _build_event_response(event)

    except Exception:
        db.rollback()
        raise


def delete_event(
    db: Session,
    event_id: UUID,
    user_id: UUID
) -> bool:

    event = event_repository.get_by_id(
        db=db,
        event_id=event_id,
        user_id=user_id
    )

    if event is None:
        return False

    try:
        event_repository.delete(db, event)
        db.commit()
        return True

    except Exception:
        db.rollback()
        raise


def complete_event(
    db: Session,
    event_id: UUID,
    user_id: UUID
) -> EventResponse | None:

    event = event_repository.get_by_id(
        db=db,
        event_id=event_id,
        user_id=user_id
    )

    if event is None:
        return None

    try:
        event = event_repository.update(
            db=db,
            event=event,
            event_data={
                "is_completed": True,
                "completed_at": datetime.now(timezone.utc)
            }
        )

        db.commit()
        db.refresh(event)

        return _build_event_response(event)

    except Exception:
        db.rollback()
        raise


def uncomplete_event(
    db: Session,
    event_id: UUID,
    user_id: UUID
) -> EventResponse | None:

    event = event_repository.get_by_id(
        db=db,
        event_id=event_id,
        user_id=user_id
    )

    if event is None:
        return None

    try:
        event = event_repository.update(
            db=db,
            event=event,
            event_data={
                "is_completed": False,
                "completed_at": None
            }
        )

        db.commit()
        db.refresh(event)

        return _build_event_response(event)

    except Exception:
        db.rollback()
        raise
