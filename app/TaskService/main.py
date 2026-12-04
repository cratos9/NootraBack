from fastapi import FastAPI

from core.config import settings
from api.routes.task import router as task_router


app = FastAPI(
    title="Task Service",
    description="A service for managing user tasks.",
    version="1.0.0",
    debug=settings.debug
)


# Register task routes
app.include_router(task_router)


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "ok",
        "service": "Task Service"
    }
