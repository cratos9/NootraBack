import uuid

from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Integer,
    String,
    text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.SubscriptionService.database.base import Base


class PaymentMethod(Base):
    __tablename__ = "payment_methods"

    __table_args__ = (
        CheckConstraint(
            "length(last_four) = 4",
            name="ck_payment_methods_last_four"
        ),
        CheckConstraint(
            "expiration_month BETWEEN 1 AND 12",
            name="ck_payment_methods_expiration_month"
        ),
        CheckConstraint(
            "expiration_year >= 2000",
            name="ck_payment_methods_expiration_year"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
        index=True
    )

    provider: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="mock",
        server_default=text("'mock'")
    )

    provider_payment_method_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        unique=True
    )

    cardholder_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    card_brand: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    last_four: Mapped[str] = mapped_column(
        String(4),
        nullable=False
    )

    expiration_month: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    expiration_year: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    is_default: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=text("false")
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
