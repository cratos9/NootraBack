
from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    DateTime,
    Text,
    UUID as SQLUUID,
    false,
    func
)

from sqlalchemy.orm import Mapped, mapped_column

from database.base import Base


class Task(Base):
    __tablename__ = "tasks"

    # Task identification
    id: Mapped[UUID] = mapped_column(
        SQLUUID(as_uuid=True),
        primary_key=True,
        default=uuid4
    )

    # Task owner
    user_id: Mapped[UUID] = mapped_column(
        SQLUUID(as_uuid=True),
        nullable=False,
        index=True
    )

    # Task information
    title: Mapped[str] = mapped_column(
        Text(),
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        Text(),
        nullable=True
    )

    # Task pinning
    is_pinned: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=false()
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now()
    )
