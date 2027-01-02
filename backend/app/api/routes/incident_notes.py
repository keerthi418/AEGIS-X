
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import require_roles
from app.database.connection import get_db
from app.database.models import User
from app.schemas.incident_note import (
    IncidentNoteCreate,
    IncidentNoteResponse
)
from app.services.incident_note_service import (
    create_incident_note,
    get_incident_notes
)

router = APIRouter(
    prefix="/api/incidents",
    tags=["Incident Notes"]
)


@router.post(
    "/{incident_id}/notes",
    response_model=IncidentNoteResponse
)
def add_incident_note(
    incident_id: int,
    note_data: IncidentNoteCreate,
    current_user: User = Depends(
        require_roles("admin", "analyst")
    ),
    db: Session = Depends(get_db)
):
    try:
        return create_incident_note(
            db=db,
            incident_id=incident_id,
            note_data=note_data,
            created_by=current_user.id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )


@router.get(
    "/{incident_id}/notes",
    response_model=list[IncidentNoteResponse]
)
def list_incident_notes(
    incident_id: int,
    current_user: User = Depends(require_roles("admin", "analyst", "viewer")),
    db: Session = Depends(get_db)
):
    try:
        return get_incident_notes(
            db=db,
            incident_id=incident_id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )
