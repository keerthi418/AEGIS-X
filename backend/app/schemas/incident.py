
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class IncidentCreate(BaseModel):
    title: str = Field(
        min_length=3,
        max_length=255
    )

    description: str = Field(
        min_length=5,
        max_length=5000
    )

    severity: Literal[
        "CRITICAL",
        "HIGH",
        "MEDIUM",
        "LOW"
    ] = "MEDIUM"

    alert_id: int | None = Field(default=None, gt=0)
    assigned_to: int | None = Field(default=None, gt=0)

    @field_validator("title", "description")
    @classmethod
    def validate_text(cls, value: str):
        if not value.strip():
            raise ValueError("Field cannot contain only whitespace.")
        return value.strip()


class IncidentUpdate(BaseModel):
    title: str | None = Field(
        default=None,
        min_length=3,
        max_length=255
    )

    description: str | None = Field(
        default=None,
        min_length=5,
        max_length=5000
    )

    severity: Literal[
        "CRITICAL",
        "HIGH",
        "MEDIUM",
        "LOW"
    ] | None = None

    status: Literal[
        "open",
        "investigating",
        "resolved"
    ] | None = None

    assigned_to: int | None = Field(default=None, gt=0)

    @field_validator("title", "description")
    @classmethod
    def validate_optional_text(cls, value):
        if value is not None:
            if not value.strip():
                raise ValueError("Field cannot contain only whitespace.")
            return value.strip()
        return value


class IncidentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    severity: str
    status: str
    alert_id: int | None
    assigned_to: int | None
    created_by: int
    created_at: datetime
    updated_at: datetime
