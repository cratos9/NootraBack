from fastapi import FastAPI

from core.config import settings
from api.routes.fast_note import router as fast_note_router


app = FastAPI(
    title="Fast Notes Service",
    description="A service for managing personal quick notes.",
    version="1.0.0",
    debug=settings.debug
)


# Register fast notes routes
app.include_router(fast_note_router)


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "ok",
        "service": "Fast Notes Service"
    }
