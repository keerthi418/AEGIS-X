
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class IncidentActionCreate(BaseModel):
    action_type: str = Field(
        min_length=3,
        max_length=100
    )

    description: str = Field(
        min_length=5,
        max_length=5000
    )

    status: Literal[
        "pending",
        "completed",
        "failed"
    ] = "pending"

    @field_validator("action_type", "description")
    @classmethod
    def validate_text(cls, value: str):
        if not value.strip():
            raise ValueError("Field cannot contain only whitespace.")
        return value.strip()


class IncidentActionUpdate(BaseModel):
    status: Literal[
        "pending",
        "completed",
        "failed"
    ]


class IncidentActionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    incident_id: int
    action_type: str
    description: str
    status: str
    performed_by: int
    created_at: datetime
