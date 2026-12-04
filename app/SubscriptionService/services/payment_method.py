from uuid import UUID, uuid4

from sqlalchemy.orm import Session

from app.SubscriptionService.repositories import (
    payment_method as payment_method_repository
)

from app.SubscriptionService.schemas.payment_method import (
    PaymentMethodCreate,
    PaymentMethodUpdate
)


def get_payment_methods(
    db: Session,
    user_id: UUID
):
    return payment_method_repository.get_all_by_user(
        db=db,
        user_id=user_id
    )


def get_payment_method(
    db: Session,
    user_id: UUID,
    payment_method_id: UUID
):
    payment_method = payment_method_repository.get_by_id(
        db=db,
        payment_method_id=payment_method_id,
        user_id=user_id
    )

    if payment_method is None:
        raise ValueError("Payment method not found")

    return payment_method


def create_payment_method(
    db: Session,
    user_id: UUID,
    payment_method_data: PaymentMethodCreate
):
    existing_methods = payment_method_repository.get_all_by_user(
        db=db,
        user_id=user_id
    )

    make_default = (
        payment_method_data.is_default or not existing_methods
    )

    try:
        if make_default:
            payment_method_repository.clear_default(
                db=db,
                user_id=user_id
            )

        data = payment_method_data.model_dump()

        data.update({
            "provider": "mock",
            "provider_payment_method_id": f"mock_pm_{uuid4().hex}",
            "is_default": make_default,
            "is_active": True
        })

        payment_method = payment_method_repository.create(
            db=db,
            user_id=user_id,
            payment_method_data=data
        )

        db.commit()
        db.refresh(payment_method)

        return payment_method

    except Exception:
        db.rollback()
        raise


def update_payment_method(
    db: Session,
    user_id: UUID,
    payment_method_id: UUID,
    payment_method_data: PaymentMethodUpdate
):
    payment_method = get_payment_method(
        db=db,
        user_id=user_id,
        payment_method_id=payment_method_id
    )

    data = payment_method_data.model_dump(
        exclude_unset=True,
        exclude_none=True
    )

    if not data:
        raise ValueError("No valid fields were provided")

    try:
        if data.get("is_default") is True:
            payment_method_repository.clear_default(
                db=db,
                user_id=user_id
            )

        elif (
            data.get("is_default") is False
            and payment_method.is_default
        ):
            other_methods = [
                method
                for method in payment_method_repository.get_all_by_user(
                    db=db,
                    user_id=user_id
                )
                if method.id != payment_method.id
            ]

            if not other_methods:
                raise ValueError(
                    "The only active payment method must remain the default"
                )

            payment_method_repository.update(
                db=db,
                payment_method=other_methods[0],
                payment_method_data={"is_default": True}
            )

        updated_method = payment_method_repository.update(
            db=db,
            payment_method=payment_method,
            payment_method_data=data
        )

        db.commit()
        db.refresh(updated_method)

        return updated_method

    except Exception:
        db.rollback()
        raise


def set_default_payment_method(
    db: Session,
    user_id: UUID,
    payment_method_id: UUID
):
    payment_method = get_payment_method(
        db=db,
        user_id=user_id,
        payment_method_id=payment_method_id
    )

    try:
        payment_method_repository.clear_default(
            db=db,
            user_id=user_id
        )

        payment_method_repository.update(
            db=db,
            payment_method=payment_method,
            payment_method_data={"is_default": True}
        )

        db.commit()
        db.refresh(payment_method)

        return payment_method

    except Exception:
        db.rollback()
        raise


def delete_payment_method(
    db: Session,
    user_id: UUID,
    payment_method_id: UUID
):
    payment_method = get_payment_method(
        db=db,
        user_id=user_id,
        payment_method_id=payment_method_id
    )

    other_methods = [
        method
        for method in payment_method_repository.get_all_by_user(
            db=db,
            user_id=user_id
        )
        if method.id != payment_method.id
    ]

    try:
        was_default = payment_method.is_default

        deleted_method = payment_method_repository.deactivate(
            db=db,
            payment_method=payment_method
        )

        if was_default and other_methods:
            payment_method_repository.update(
                db=db,
                payment_method=other_methods[0],
                payment_method_data={"is_default": True}
            )

        db.commit()
        db.refresh(deleted_method)

        return deleted_method

    except Exception:
        db.rollback()
        raise
