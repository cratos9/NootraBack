from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.SubscriptionService.database.session import get_db
from app.SubscriptionService.services import plan as plan_service

from app.SubscriptionService.schemas.plan import (
    PlanCode,
    PlanCategory,
    PlanResponse
)


router = APIRouter(
    prefix="/plans",
    tags=["Plans"]
)


@router.get(
    "/",
    response_model=list[PlanResponse],
    summary="Get available plans"
)
def get_plans(
    category: PlanCategory = Query(default="individual"),
    db: Session = Depends(get_db)
):
    return plan_service.get_plans(
        db=db,
        category=category
    )


@router.get(
    "/{plan_code}",
    response_model=PlanResponse,
    summary="Get plan by code"
)
def get_plan(
    plan_code: PlanCode,
    category: PlanCategory = Query(default="individual"),
    db: Session = Depends(get_db)
):
    plan = plan_service.get_plan_by_code(
        db=db,
        code=plan_code,
        category=category
    )

    if plan is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Plan not found"
        )

    return plan