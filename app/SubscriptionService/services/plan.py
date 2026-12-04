from sqlalchemy.orm import Session

from app.SubscriptionService.repositories import plan as plan_repository


def get_plans(
    db: Session,
    category: str = "individual"
):
    return plan_repository.get_active_plans(
        db=db,
        category=category
    )


def get_plan_by_code(
    db: Session,
    code: str,
    category: str = "individual"
):
    return plan_repository.get_by_code(
        db=db,
        code=code,
        category=category
    )
