from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class PaymentMethodCreate(BaseModel):
    cardholder_name: str = Field(min_length=1, max_length=100)
    card_brand: str = Field(min_length=1, max_length=30)
    last_four: str = Field(pattern=r"^\d{4}$")
    expiration_month: int = Field(ge=1, le=12)
    expiration_year: int = Field(ge=2000)

    is_default: bool = False

    @field_validator("cardholder_name", "card_brand")
    @classmethod
    def validate_text(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("This field cannot be empty")

        return value


class PaymentMethodUpdate(BaseModel):
    cardholder_name: str | None = Field(default=None, min_length=1, max_length=100)
    expiration_month: int | None = Field(default=None, ge=1, le=12)
    expiration_year: int | None = Field(default=None, ge=2000)
    is_default: bool | None = None

    @field_validator("cardholder_name")
    @classmethod
    def validate_cardholder_name(cls, value):
        if value is None:
            return value

        value = value.strip()

        if not value:
            raise ValueError("Cardholder name cannot be empty")

        return value

    @model_validator(mode="after")
    def validate_update(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided")

        return self


class PaymentMethodResponse(BaseModel):
    id: UUID
    user_id: UUID
    provider: str
    cardholder_name: str
    card_brand: str
    last_four: str
    expiration_month: int
    expiration_year: int
    is_default: bool
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PaymentMethodActionResponse(BaseModel):
    message: str
    payment_method_id: UUID | None = None
