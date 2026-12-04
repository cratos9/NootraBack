from uuid import UUID

from sqlalchemy.orm import Session

from app.SubscriptionService.models.payment_transaction import PaymentTransaction


def get_all_by_user(
    db: Session,
    user_id: UUID
) -> list[PaymentTransaction]:

    return db.query(PaymentTransaction).filter(
        PaymentTransaction.user_id == user_id
    ).order_by(
        PaymentTransaction.created_at.desc()
    ).all()


def get_by_id(
    db: Session,
    transaction_id: UUID,
    user_id: UUID
) -> PaymentTransaction | None:

    return db.query(PaymentTransaction).filter(
        PaymentTransaction.id == transaction_id,
        PaymentTransaction.user_id == user_id
    ).first()


def get_by_subscription(
    db: Session,
    subscription_id: UUID,
    user_id: UUID
) -> list[PaymentTransaction]:

    return db.query(PaymentTransaction).filter(
        PaymentTransaction.subscription_id == subscription_id,
        PaymentTransaction.user_id == user_id
    ).order_by(
        PaymentTransaction.created_at.desc()
    ).all()


def create(
    db: Session,
    transaction_data: dict,
    user_id: UUID
) -> PaymentTransaction:

    transaction = PaymentTransaction(
        user_id=user_id,
        **transaction_data
    )

    db.add(transaction)
    db.flush()

    return transaction


def update(
    db: Session,
    transaction: PaymentTransaction,
    transaction_data: dict
) -> PaymentTransaction:

    for key, value in transaction_data.items():
        setattr(transaction, key, value)

    db.flush()

    return transaction
