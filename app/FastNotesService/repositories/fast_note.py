from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from models.fast_note import FastNote
from schemas.fast_note import FastNoteCreate


# Create a new fast note
def create(
    db: Session,
    data: FastNoteCreate,
    user_id: UUID
) -> FastNote:

    fast_note = FastNote(
        user_id=user_id,
        **data.model_dump()
    )

    db.add(fast_note)
    db.flush()

    return fast_note


# Get all notes belonging to a user
def get_all(
    db: Session,
    user_id: UUID
) -> list[FastNote]:

    statement = (
        select(FastNote)
        .where(FastNote.user_id == user_id)
        .order_by(FastNote.created_at.desc())
    )

    return list(db.scalars(statement).all())


# Get one note by ID and owner
def get_by_id(
    db: Session,
    note_id: UUID,
    user_id: UUID
) -> FastNote | None:

    statement = select(FastNote).where(
        FastNote.id == note_id,
        FastNote.user_id == user_id
    )

    return db.scalar(statement)


# Delete an existing note
def delete(
    db: Session,
    fast_note: FastNote
) -> None:

    db.delete(fast_note)
    db.flush()
