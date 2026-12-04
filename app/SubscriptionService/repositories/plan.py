from sqlalchemy.orm import Session

from app.SubscriptionService.models.plan import Plan


def get_active_plans(
    db: Session,
    category: str = "individual"
) -> list[Plan]:

    return db.query(Plan).filter(
        Plan.is_active.is_(True),
        Plan.category == category
    ).order_by(Plan.price.asc()).all()


def get_by_code(
    db: Session,
    code: str,
    category: str = "individual"
) -> Plan | None:

    return db.query(Plan).filter(
        Plan.code == code,
        Plan.category == category,
        Plan.is_active.is_(True)
    ).first()


def get_by_id(
    db: Session,
    plan_id
) -> Plan | None:

    return db.query(Plan).filter(
        Plan.id == plan_id,
        Plan.is_active.is_(True)
    ).first()
