from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.SubscriptionService.schemas.plan import PlanCode


SubscriptionStatus = Literal[
    "active",
    "paused",
    "past_due",
    "canceled"
]

BillingCycle = Literal["monthly"]


class SubscriptionCreate(BaseModel):
    plan_code: PlanCode
    auto_renew: bool = True


class SubscriptionChangePlan(BaseModel):
    plan_code: PlanCode


class SubscriptionResponse(BaseModel):
    id: UUID
    user_id: UUID
    plan_id: UUID
    status: SubscriptionStatus
    billing_cycle: BillingCycle
    current_period_start: datetime
    current_period_end: datetime
    auto_renew: bool
    cancel_at_period_end: bool
    cancellation_requested_at: datetime | None
    paused_at: datetime | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SubscriptionActionResponse(BaseModel):
    message: str
    status: SubscriptionStatus
    current_period_end: datetime | None = None
