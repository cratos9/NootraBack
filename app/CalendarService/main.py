from fastapi import FastAPI

from app.CalendarService.api.routes.event import router as event_router
from app.CalendarService.core.config import settings


app = FastAPI(
    title=settings.app_name,
    description="Calendar Service for managing scheduled events.",
    version="1.0.0",
    debug=settings.debug
)


# Register Calendar Events routes
app.include_router(event_router)


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": settings.app_name
    }