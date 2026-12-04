from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.SubscriptionService.api.dependencies.auth import get_current_user
from app.SubscriptionService.database.session import get_db

from app.SubscriptionService.services import (
    payment_method as payment_method_service
)

from app.SubscriptionService.schemas.payment_method import (
    PaymentMethodCreate,
    PaymentMethodUpdate,
    PaymentMethodResponse
)


router = APIRouter(
    prefix="/payment-methods",
    tags=["Payment Methods"]
)


@router.get(
    "/",
    response_model=list[PaymentMethodResponse],
    summary="Get user payment methods"
)
def get_payment_methods(
    user_id: UUID = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return payment_method_service.get_payment_methods(
        db=db,
        user_id=user_id
    )


@router.get(
    "/{payment_method_id}",
    response_model=PaymentMethodResponse,
    summary="Get payment method by ID"
)
def get_payment_method(
    payment_method_id: UUID,
    user_id: UUID = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        return payment_method_service.get_payment_method(
            db=db,
            user_id=user_id,
            payment_method_id=payment_method_id
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )


@router.post(
    "/",
    response_model=PaymentMethodResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add payment method"
)
def create_payment_method(
    payment_method_data: PaymentMethodCreate,
    user_id: UUID = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        return payment_method_service.create_payment_method(
            db=db,
            user_id=user_id,
            payment_method_data=payment_method_data
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )


@router.put(
    "/{payment_method_id}",
    response_model=PaymentMethodResponse,
    summary="Update payment method"
)
def update_payment_method(
    payment_method_id: UUID,
    payment_method_data: PaymentMethodUpdate,
    user_id: UUID = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        return payment_method_service.update_payment_method(
            db=db,
            user_id=user_id,
            payment_method_id=payment_method_id,
            payment_method_data=payment_method_data
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )


@router.patch(
    "/{payment_method_id}/default",
    response_model=PaymentMethodResponse,
    summary="Set default payment method"
)
def set_default_payment_method(
    payment_method_id: UUID,
    user_id: UUID = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        return payment_method_service.set_default_payment_method(
            db=db,
            user_id=user_id,
            payment_method_id=payment_method_id
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )


@router.delete(
    "/{payment_method_id}",
    response_model=PaymentMethodResponse,
    summary="Delete payment method"
)
def delete_payment_method(
    payment_method_id: UUID,
    user_id: UUID = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        return payment_method_service.delete_payment_method(
            db=db,
            user_id=user_id,
            payment_method_id=payment_method_id
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )