
from sqlalchemy.orm import Session

from app.database.models import Incident, IncidentNote
from app.schemas.incident_note import IncidentNoteCreate


def create_incident_note(
    db: Session,
    incident_id: int,
    note_data: IncidentNoteCreate,
    created_by: int
):
    incident = (
        db.query(Incident)
        .filter(Incident.id == incident_id)
        .first()
    )

    if not incident:
        raise ValueError("Incident not found.")

    note = IncidentNote(
        incident_id=incident_id,
        note=note_data.note,
        created_by=created_by
    )

    try:
        db.add(note)
        db.commit()
        db.refresh(note)
        return note

    except Exception:
        db.rollback()
        raise


def get_incident_notes(
    db: Session,
    incident_id: int
):
    incident = (
        db.query(Incident)
        .filter(Incident.id == incident_id)
        .first()
    )

    if not incident:
        raise ValueError("Incident not found.")

    return (
        db.query(IncidentNote)
        .filter(IncidentNote.incident_id == incident_id)
        .order_by(IncidentNote.created_at.desc())
        .all()
    )
