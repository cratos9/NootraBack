from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.SubscriptionService.api.dependencies.auth import get_current_user
from app.SubscriptionService.database.session import get_db

from app.SubscriptionService.services import (
    payment_transaction as transaction_service
)

from app.SubscriptionService.schemas.payment_transaction import (
    PaymentTransactionResponse
)


router = APIRouter(
    prefix="/payment-transactions",
    tags=["Payment Transactions"]
)


@router.get(
    "/",
    response_model=list[PaymentTransactionResponse],
    summary="Get user payment history"
)
def get_payment_transactions(
    user_id: UUID = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return transaction_service.get_payment_transactions(
        db=db,
        user_id=user_id
    )


@router.get(
    "/subscription/{subscription_id}",
    response_model=list[PaymentTransactionResponse],
    summary="Get subscription payment history"
)
def get_subscription_transactions(
    subscription_id: UUID,
    user_id: UUID = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        return transaction_service.get_subscription_transactions(
            db=db,
            user_id=user_id,
            subscription_id=subscription_id
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )


@router.get(
    "/{transaction_id}",
    response_model=PaymentTransactionResponse,
    summary="Get payment transaction by ID"
)
def get_payment_transaction(
    transaction_id: UUID,
    user_id: UUID = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        return transaction_service.get_payment_transaction(
            db=db,
            user_id=user_id,
            transaction_id=transaction_id
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )
