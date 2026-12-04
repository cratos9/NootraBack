from datetime import datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


TransactionType = Literal[
    "initial",
    "renewal",
    "plan_change"
]

TransactionStatus = Literal[
    "pending",
    "succeeded",
    "failed",
    "refunded"
]


class PaymentTransactionResponse(BaseModel):
    id: UUID
    user_id: UUID
    subscription_id: UUID
    payment_method_id: UUID | None
    provider: str
    provider_transaction_id: str
    transaction_type: TransactionType
    amount: Decimal
    currency: str
    status: TransactionStatus
    description: str | None
    failure_reason: str | None
    billing_period_start: datetime | None
    billing_period_end: datetime | None
    processed_at: datetime | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
