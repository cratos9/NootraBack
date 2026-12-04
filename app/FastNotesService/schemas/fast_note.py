from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


# Allowed note colors
FastNoteColor = Literal[
    "yellow",
    "green",
    "red",
    "pink",
    "blue",
    "purple",
    "orange"
]


# Schema for creating a fast note
class FastNoteCreate(BaseModel):
    note: str = Field(min_length=1, max_length=150)
    color: FastNoteColor

    @field_validator("note")
    @classmethod
    def validate_note(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Note cannot be empty")

        return value


# Schema for returning a fast note
class FastNoteResponse(BaseModel):
    id: UUID
    note: str
    color: FastNoteColor
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
