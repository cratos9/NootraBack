from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    String,
    UUID as SQLUUID,
    func
)
from sqlalchemy.orm import Mapped, mapped_column

from database.base import Base


class FastNote(Base):
    __tablename__ = "fast_notes"

    __table_args__ = (
        CheckConstraint(
            "length(trim(note)) > 0",
            name="ck_fast_notes_note_not_empty"
        ),
        CheckConstraint(
            "color IN ('yellow', 'green', 'red', 'pink', "
            "'blue', 'purple', 'orange')",
            name="ck_fast_notes_color"
        ),
    )

    # Note identification
    id: Mapped[UUID] = mapped_column(
        SQLUUID(as_uuid=True),
        primary_key=True,
        default=uuid4
    )

    # Note owner
    user_id: Mapped[UUID] = mapped_column(
        SQLUUID(as_uuid=True),
        nullable=False,
        index=True
    )

    # Note content
    note: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    # Note color
    color: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    # Creation timestamp
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )
