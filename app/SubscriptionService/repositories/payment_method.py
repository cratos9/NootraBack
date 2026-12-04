from uuid import UUID

from sqlalchemy.orm import Session

from app.SubscriptionService.models.payment_method import PaymentMethod


def get_all_by_user(
    db: Session,
    user_id: UUID
) -> list[PaymentMethod]:

    return db.query(PaymentMethod).filter(
        PaymentMethod.user_id == user_id,
        PaymentMethod.is_active.is_(True)
    ).order_by(
        PaymentMethod.is_default.desc(),
        PaymentMethod.created_at.desc()
    ).all()


def get_by_id(
    db: Session,
    payment_method_id: UUID,
    user_id: UUID
) -> PaymentMethod | None:

    return db.query(PaymentMethod).filter(
        PaymentMethod.id == payment_method_id,
        PaymentMethod.user_id == user_id,
        PaymentMethod.is_active.is_(True)
    ).first()


def get_default_by_user(
    db: Session,
    user_id: UUID
) -> PaymentMethod | None:

    return db.query(PaymentMethod).filter(
        PaymentMethod.user_id == user_id,
        PaymentMethod.is_active.is_(True),
        PaymentMethod.is_default.is_(True)
    ).first()


def clear_default(
    db: Session,
    user_id: UUID
) -> None:

    methods = db.query(PaymentMethod).filter(
        PaymentMethod.user_id == user_id,
        PaymentMethod.is_active.is_(True),
        PaymentMethod.is_default.is_(True)
    ).all()

    for method in methods:
        method.is_default = False

    db.flush()


def create(
    db: Session,
    user_id: UUID,
    payment_method_data: dict
) -> PaymentMethod:

    payment_method = PaymentMethod(
        user_id=user_id,
        **payment_method_data
    )

    db.add(payment_method)
    db.flush()

    return payment_method


def update(
    db: Session,
    payment_method: PaymentMethod,
    payment_method_data: dict
) -> PaymentMethod:

    for key, value in payment_method_data.items():
        setattr(payment_method, key, value)

    db.flush()

    return payment_method


def deactivate(
    db: Session,
    payment_method: PaymentMethod
) -> PaymentMethod:

    payment_method.is_active = False
    payment_method.is_default = False

    db.flush()

    return payment_method
