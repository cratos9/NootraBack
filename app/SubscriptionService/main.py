from fastapi import FastAPI

from core.config import settings

from api.routes.plan import router as plan_router
from api.routes.subscription import router as subscription_router
from api.routes.payment_method import router as payment_method_router
from api.routes.payment_transaction import router as payment_transaction_router


app = FastAPI(
    title=settings.app_name,
    description="Service for managing subscriptions, plans and payments.",
    version="1.0.0",
    debug=settings.debug
)

app.include_router(plan_router)
app.include_router(subscription_router)
app.include_router(payment_method_router)
app.include_router(payment_transaction_router)


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "ok",
        "service": settings.app_name
    }