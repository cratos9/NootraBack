from datetime import datetime
from decimal import Decimal
from uuid import UUID
from typing import Literal

from pydantic import BaseModel, ConfigDict


PlanCode = Literal["free", "pro", "mega"]

PlanCategory = Literal["individual"]

AIModelTier = Literal["basic", "advanced"]


class PlanResponse(BaseModel):
    id: UUID
    code: PlanCode
    name: str
    category: PlanCategory
    description: str | None
    price: Decimal
    currency: str
    ai_model_tier: AIModelTier
    monthly_ai_queries: int
    max_books: int
    max_notes_per_book: int
    max_attachments_per_note: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
