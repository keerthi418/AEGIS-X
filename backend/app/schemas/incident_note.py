
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class IncidentNoteCreate(BaseModel):
    note: str = Field(
        min_length=3,
        max_length=5000
    )

    @field_validator("note")
    @classmethod
    def validate_note(cls, value: str):
        if not value.strip():
            raise ValueError("Note cannot contain only whitespace.")
        return value.strip()


class IncidentNoteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    incident_id: int
    note: str
    created_by: int
    created_at: datetime
