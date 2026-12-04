from uuid import UUID

from sqlalchemy.orm import Session

from app.SubscriptionService.repositories import (
    payment_transaction as transaction_repository,
    subscription as subscription_repository
)


def get_payment_transactions(
    db: Session,
    user_id: UUID
):
    return transaction_repository.get_all_by_user(
        db=db,
        user_id=user_id
    )


def get_payment_transaction(
    db: Session,
    user_id: UUID,
    transaction_id: UUID
):
    transaction = transaction_repository.get_by_id(
        db=db,
        transaction_id=transaction_id,
        user_id=user_id
    )

    if transaction is None:
        raise ValueError("Payment transaction not found")

    return transaction


def get_subscription_transactions(
    db: Session,
    user_id: UUID,
    subscription_id: UUID
):
    subscription = subscription_repository.get_by_id(
        db=db,
        subscription_id=subscription_id,
        user_id=user_id
    )

    if subscription is None:
        raise ValueError("Subscription not found")

    return transaction_repository.get_by_subscription(
        db=db,
        subscription_id=subscription_id,
        user_id=user_id
    )
