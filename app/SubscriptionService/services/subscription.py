from calendar import monthrange
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.orm import Session

from app.SubscriptionService.repositories import plan as plan_repository
from app.SubscriptionService.repositories import subscription as subscription_repository
from app.SubscriptionService.repositories import payment_method as payment_method_repository
from app.SubscriptionService.repositories import payment_transaction as transaction_repository

from app.SubscriptionService.providers import MockPaymentProvider


def _add_one_month(value: datetime) -> datetime:
    """
    Calculate the next monthly billing date.
    """
    month = value.month % 12 + 1
    year = value.year + (1 if value.month == 12 else 0)

    day = min(value.day, monthrange(year, month)[1])

    return value.replace(
        year=year,
        month=month,
        day=day
    )


def get_current_subscription(
    db: Session,
    user_id: UUID
):
    return subscription_repository.get_current_by_user(
        db=db,
        user_id=user_id
    )


def subscribe_to_plan(
    db: Session,
    user_id: UUID,
    plan_code: str,
    auto_renew: bool = True
):
    plan = plan_repository.get_by_code(
        db=db,
        code=plan_code
    )

    if plan is None:
        raise ValueError("Plan not found")

    current_subscription = subscription_repository.get_current_by_user(
        db=db,
        user_id=user_id
    )

    if current_subscription is not None:
        raise ValueError(
            "You already have a subscription. Use the change plan option."
        )

    now = datetime.now(timezone.utc)
    period_end = _add_one_month(now)

    payment_method = None

    if plan.price > 0:
        payment_method = payment_method_repository.get_default_by_user(
            db=db,
            user_id=user_id
        )

        if payment_method is None:
            raise ValueError(
                "A default payment method is required for this plan"
            )

    try:
        subscription = subscription_repository.create(
            db=db,
            user_id=user_id,
            plan_id=plan.id,
            current_period_start=now,
            current_period_end=period_end,
            auto_renew=auto_renew if plan.price > 0 else False
        )

        payment_error = None

        if payment_method is not None:
            result = MockPaymentProvider.charge(
                payment_method=payment_method,
                amount=plan.price,
                currency=plan.currency
            )

            transaction_repository.create(
                db=db,
                user_id=user_id,
                transaction_data={
                    "subscription_id": subscription.id,
                    "payment_method_id": payment_method.id,
                    "provider": "mock",
                    "provider_transaction_id": result.transaction_id,
                    "transaction_type": "initial",
                    "amount": plan.price,
                    "currency": plan.currency,
                    "status": "succeeded" if result.success else "failed",
                    "description": result.message,
                    "failure_reason": None if result.success else result.message,
                    "billing_period_start": now,
                    "billing_period_end": period_end,
                    "processed_at": datetime.now(timezone.utc)
                }
            )

            if not result.success:
                subscription_repository.update(
                    db=db,
                    subscription=subscription,
                    subscription_data={
                        "status": "past_due",
                        "auto_renew": False
                    }
                )

                payment_error = result.message

        db.commit()
        db.refresh(subscription)

    except Exception:
        db.rollback()
        raise

    if payment_error is not None:
        raise ValueError(f"Payment failed: {payment_error}")

    return subscription


def change_plan(
    db: Session,
    user_id: UUID,
    plan_code: str
):
    subscription = subscription_repository.get_current_by_user(
        db=db,
        user_id=user_id
    )

    if subscription is None:
        raise ValueError("No active subscription found")

    if subscription.status != "active":
        raise ValueError("Only active subscriptions can change plans")

    new_plan = plan_repository.get_by_code(
        db=db,
        code=plan_code
    )

    if new_plan is None:
        raise ValueError("Plan not found")

    if new_plan.code == "free":
        raise ValueError(
            "To return to the Free plan, cancel your current subscription"
        )

    if subscription.plan_id == new_plan.id:
        raise ValueError("You are already subscribed to this plan")

    payment_method = payment_method_repository.get_default_by_user(
        db=db,
        user_id=user_id
    )

    if payment_method is None:
        raise ValueError(
            "A default payment method is required to change plans"
        )

    now = datetime.now(timezone.utc)
    period_end = _add_one_month(now)

    try:
        result = MockPaymentProvider.charge(
            payment_method=payment_method,
            amount=new_plan.price,
            currency=new_plan.currency
        )

        transaction_repository.create(
            db=db,
            user_id=user_id,
            transaction_data={
                "subscription_id": subscription.id,
                "payment_method_id": payment_method.id,
                "provider": "mock",
                "provider_transaction_id": result.transaction_id,
                "transaction_type": "plan_change",
                "amount": new_plan.price,
                "currency": new_plan.currency,
                "status": "succeeded" if result.success else "failed",
                "description": result.message,
                "failure_reason": None if result.success else result.message,
                "billing_period_start": now,
                "billing_period_end": period_end,
                "processed_at": datetime.now(timezone.utc)
            }
        )

        if result.success:
            subscription_repository.update(
                db=db,
                subscription=subscription,
                subscription_data={
                    "plan_id": new_plan.id,
                    "current_period_start": now,
                    "current_period_end": period_end,
                    "status": "active",
                    "auto_renew": True,
                    "cancel_at_period_end": False,
                    "cancellation_requested_at": None,
                    "paused_at": None
                }
            )

        db.commit()
        db.refresh(subscription)

    except Exception:
        db.rollback()
        raise

    if not result.success:
        raise ValueError(f"Payment failed: {result.message}")

    return subscription


def cancel_subscription(
    db: Session,
    user_id: UUID
):
    subscription = subscription_repository.get_current_by_user(
        db=db,
        user_id=user_id
    )

    if subscription is None:
        raise ValueError("No subscription found")

    if subscription.cancel_at_period_end:
        raise ValueError("Subscription is already scheduled for cancellation")

    now = datetime.now(timezone.utc)

    try:
        subscription_repository.update(
            db=db,
            subscription=subscription,
            subscription_data={
                "auto_renew": False,
                "cancel_at_period_end": True,
                "cancellation_requested_at": now
            }
        )

        db.commit()
        db.refresh(subscription)

        return subscription

    except Exception:
        db.rollback()
        raise


def pause_subscription(
    db: Session,
    user_id: UUID
):
    subscription = subscription_repository.get_current_by_user(
        db=db,
        user_id=user_id
    )

    if subscription is None:
        raise ValueError("No subscription found")

    if subscription.status != "active":
        raise ValueError("Only active subscriptions can be paused")

    now = datetime.now(timezone.utc)

    try:
        subscription_repository.update(
            db=db,
            subscription=subscription,
            subscription_data={
                "status": "paused",
                "paused_at": now,
                "auto_renew": False
            }
        )

        db.commit()
        db.refresh(subscription)

        return subscription

    except Exception:
        db.rollback()
        raise
