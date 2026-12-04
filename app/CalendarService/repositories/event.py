from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.orm import Session

from app.CalendarService.models.event import Event


def create(db: Session, event_data: dict, user_id: UUID) -> Event:
    event = Event(
        user_id=user_id,
        **event_data
    )

    db.add(event)
    db.flush()

    return event


def get_all(
    db: Session,
    user_id: UUID,
    status: str | None = None,
    priority: str | None = None,
    start_date_from: datetime | None = None,
    start_date_to: datetime | None = None
) -> list[Event]:

    query = db.query(Event).filter(Event.user_id == user_id)

    now = datetime.now(timezone.utc)

    if status == "completed":
        query = query.filter(Event.is_completed.is_(True))

    elif status == "pending":
        query = query.filter(
            Event.is_completed.is_(False),
            Event.end_datetime >= now
        )

    elif status == "expired":
        query = query.filter(
            Event.is_completed.is_(False),
            Event.end_datetime < now
        )

    if priority:
        query = query.filter(Event.priority == priority)

    if start_date_from:
        query = query.filter(Event.start_datetime >= start_date_from)

    if start_date_to:
        query = query.filter(Event.start_datetime <= start_date_to)

    return query.order_by(Event.start_datetime.asc()).all()


def get_by_id(
    db: Session,
    event_id: UUID,
    user_id: UUID
) -> Event | None:

    return db.query(Event).filter(
        Event.id == event_id,
        Event.user_id == user_id
    ).first()


def update(
    db: Session,
    event: Event,
    event_data: dict
) -> Event:

    for key, value in event_data.items():
        setattr(event, key, value)

    event.updated_at = datetime.now(timezone.utc)

    db.flush()

    return event


def delete(db: Session, event: Event) -> None:
    db.delete(event)
    db.flush()
