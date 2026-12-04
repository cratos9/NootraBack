from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.orm import Session

from app.SubscriptionService.models.subscription import Subscription


def get_current_by_user(
    db: Session,
    user_id: UUID
) -> Subscription | None:

    return db.query(Subscription).filter(
        Subscription.user_id == user_id,
        Subscription.status.in_(["active", "paused", "past_due"])
    ).order_by(
        Subscription.created_at.desc()
    ).first()


def get_by_id(
    db: Session,
    subscription_id: UUID,
    user_id: UUID
) -> Subscription | None:

    return db.query(Subscription).filter(
        Subscription.id == subscription_id,
        Subscription.user_id == user_id
    ).first()


def get_all_by_user(
    db: Session,
    user_id: UUID
) -> list[Subscription]:

    return db.query(Subscription).filter(
        Subscription.user_id == user_id
    ).order_by(
        Subscription.created_at.desc()
    ).all()


def create(
    db: Session,
    user_id: UUID,
    plan_id: UUID,
    current_period_start: datetime,
    current_period_end: datetime,
    auto_renew: bool = True
) -> Subscription:

    subscription = Subscription(
        user_id=user_id,
        plan_id=plan_id,
        current_period_start=current_period_start,
        current_period_end=current_period_end,
        auto_renew=auto_renew
    )

    db.add(subscription)
    db.flush()

    return subscription


def update(
    db: Session,
    subscription: Subscription,
    subscription_data: dict
) -> Subscription:

    for key, value in subscription_data.items():
        setattr(subscription, key, value)

    subscription.updated_at = datetime.now(timezone.utc)

    db.flush()

    return subscription
