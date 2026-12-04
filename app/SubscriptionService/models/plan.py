import uuid

from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Integer,
    Numeric,
    String,
    Text,
    text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.SubscriptionService.database.base import Base


class Plan(Base):
    __tablename__ = "plans"

    __table_args__ = (
        CheckConstraint(
            "ai_model_tier IN ('basic', 'advanced')",
            name="ck_plans_ai_model_tier"
        ),
        CheckConstraint(
            "price >= 0",
            name="ck_plans_price_nonnegative"
        ),
        CheckConstraint(
            "monthly_ai_queries >= 0",
            name="ck_plans_ai_queries_nonnegative"
        ),
        CheckConstraint(
            "max_books >= 0 AND max_notes_per_book >= 0 "
            "AND max_attachments_per_note >= 0",
            name="ck_plans_limits_nonnegative"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    code: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        unique=True,
        index=True
    )

    name: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    category: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="individual",
        server_default=text("'individual'")
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        default=Decimal("0.00"),
        server_default=text("0.00")
    )

    currency: Mapped[str] = mapped_column(
        String(3),
        nullable=False,
        default="MXN",
        server_default=text("'MXN'")
    )

    ai_model_tier: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    monthly_ai_queries: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    max_books: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    max_notes_per_book: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    max_attachments_per_note: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("true")
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=text("CURRENT_TIMESTAMP")
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        server_default=text("CURRENT_TIMESTAMP")
    )
