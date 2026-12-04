import logging
from uuid import UUID

from sqlalchemy.orm import Session

from models.fast_note import FastNote
from repositories import fast_note as repo
from schemas.fast_note import FastNoteCreate


logger = logging.getLogger(__name__)


# Create a new fast note
def create_fast_note(
    db: Session,
    data: FastNoteCreate,
    user_id: UUID
) -> FastNote:

    try:
        fast_note = repo.create(
            db=db,
            data=data,
            user_id=user_id
        )

        db.commit()
        db.refresh(fast_note)

        logger.info("Fast note created: %s", fast_note.id)

        return fast_note

    except Exception:
        db.rollback()
        logger.exception("Error creating fast note")
        raise


# Get all fast notes belonging to a user
def get_fast_notes(
    db: Session,
    user_id: UUID
) -> list[FastNote]:

    return repo.get_all(
        db=db,
        user_id=user_id
    )


# Delete a fast note
def delete_fast_note(
    db: Session,
    note_id: UUID,
    user_id: UUID
) -> bool:

    try:
        fast_note = repo.get_by_id(
            db=db,
            note_id=note_id,
            user_id=user_id
        )

        if fast_note is None:
            return False

        repo.delete(
            db=db,
            fast_note=fast_note
        )

        db.commit()

        logger.info("Fast note deleted: %s", note_id)

        return True

    except Exception:
        db.rollback()
        logger.exception("Error deleting fast note")
        raise
