import uuid

from datetime import datetime, timezone
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


EventPriority = Literal["low", "medium", "high", "urgent"]

EventColor = Literal[
    "yellow", "green", "red", "pink",
    "blue", "purple", "orange"
]

EventStatus = Literal["pending", "completed", "expired"]


class EventCreate(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    description: str | None = None
    priority: EventPriority = "medium"
    color: EventColor = "blue"
    start_datetime: datetime
    end_datetime: datetime
    all_day: bool = False

    @field_validator("title")
    @classmethod
    def validate_title(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("Title cannot be empty")
        return value

    @field_validator("start_datetime", "end_datetime")
    @classmethod
    def convert_to_utc(cls, value):
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("Datetime must include timezone information")
        return value.astimezone(timezone.utc)

    @model_validator(mode="after")
    def validate_date_range(self):
        if self.end_datetime < self.start_datetime:
            raise ValueError("End datetime cannot precede start datetime")
        return self


class EventUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=150)
    description: str | None = None
    priority: EventPriority | None = None
    color: EventColor | None = None
    start_datetime: datetime | None = None
    end_datetime: datetime | None = None
    all_day: bool | None = None

    @field_validator("title")
    @classmethod
    def validate_title(cls, value):
        if value is None:
            return value

        value = value.strip()
        if not value:
            raise ValueError("Title cannot be empty")
        return value

    @field_validator("start_datetime", "end_datetime")
    @classmethod
    def convert_to_utc(cls, value):
        if value is None:
            return value

        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("Datetime must include timezone information")

        return value.astimezone(timezone.utc)

    @model_validator(mode="after")
    def validate_update(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided")

        if (
            self.start_datetime is not None
            and self.end_datetime is not None
            and self.end_datetime < self.start_datetime
        ):
            raise ValueError("End datetime cannot precede start datetime")

        return self


class EventResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    title: str
    description: str | None
    priority: EventPriority
    color: EventColor
    start_datetime: datetime
    end_datetime: datetime
    all_day: bool
    is_completed: bool
    completed_at: datetime | None
    created_at: datetime
    updated_at: datetime
    status: EventStatus

    model_config = ConfigDict(from_attributes=True)
