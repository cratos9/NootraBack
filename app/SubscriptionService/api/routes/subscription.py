from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.SubscriptionService.api.dependencies.auth import get_current_user
from app.SubscriptionService.database.session import get_db
from app.SubscriptionService.services import subscription as subscription_service

from app.SubscriptionService.schemas.subscription import (
    SubscriptionCreate,
    SubscriptionChangePlan,
    SubscriptionResponse
)


router = APIRouter(
    prefix="/subscriptions",
    tags=["Subscriptions"]
)


@router.get(
    "/current",
    response_model=SubscriptionResponse | None,
    summary="Get current subscription"
)
def get_current_subscription(
    user_id: UUID = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return subscription_service.get_current_subscription(
        db=db,
        user_id=user_id
    )


@router.post(
    "/",
    response_model=SubscriptionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Subscribe to a plan"
)
def subscribe_to_plan(
    subscription_data: SubscriptionCreate,
    user_id: UUID = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        return subscription_service.subscribe_to_plan(
            db=db,
            user_id=user_id,
            plan_code=subscription_data.plan_code,
            auto_renew=subscription_data.auto_renew
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )


@router.patch(
    "/plan",
    response_model=SubscriptionResponse,
    summary="Change subscription plan"
)
def change_plan(
    subscription_data: SubscriptionChangePlan,
    user_id: UUID = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        return subscription_service.change_plan(
            db=db,
            user_id=user_id,
            plan_code=subscription_data.plan_code
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )


@router.post(
    "/cancel",
    response_model=SubscriptionResponse,
    summary="Cancel subscription"
)
def cancel_subscription(
    user_id: UUID = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        return subscription_service.cancel_subscription(
            db=db,
            user_id=user_id
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )


@router.post(
    "/pause",
    response_model=SubscriptionResponse,
    summary="Pause subscription"
)
def pause_subscription(
    user_id: UUID = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        return subscription_service.pause_subscription(
            db=db,
            user_id=user_id
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )