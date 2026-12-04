from decimal import Decimal

from app.SubscriptionService.database.session import SessionLocal
from app.SubscriptionService.models.plan import Plan


PLANS = [
    {
        "code": "free",
        "name": "Free",
        "category": "individual",
        "description": "Free individual subscription plan.",
        "price": Decimal("0.00"),
        "currency": "MXN",
        "ai_model_tier": "basic",
        "monthly_ai_queries": 100,
        "max_books": 10,
        "max_notes_per_book": 20,
        "max_attachments_per_note": 5,
    },
    {
        "code": "pro",
        "name": "Pro",
        "category": "individual",
        "description": "Pro individual subscription plan.",
        "price": Decimal("150.00"),
        "currency": "MXN",
        "ai_model_tier": "advanced",
        "monthly_ai_queries": 300,
        "max_books": 30,
        "max_notes_per_book": 40,
        "max_attachments_per_note": 10,
    },
    {
        "code": "mega",
        "name": "Mega",
        "category": "individual",
        "description": "Mega individual subscription plan.",
        "price": Decimal("200.00"),
        "currency": "MXN",
        "ai_model_tier": "advanced",
        "monthly_ai_queries": 500,
        "max_books": 50,
        "max_notes_per_book": 100,
        "max_attachments_per_note": 20,
    },
]


def seed_plans():
    db = SessionLocal()

    try:
        for plan_data in PLANS:
            existing_plan = db.query(Plan).filter(
                Plan.code == plan_data["code"]
            ).first()

            if existing_plan:
                print(f"Already exists: {plan_data['name']}")
                continue

            db.add(Plan(**plan_data))
            print(f"Created: {plan_data['name']}")

        db.commit()
        print("\nPlans registered successfully.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_plans()