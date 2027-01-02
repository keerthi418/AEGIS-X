
from sqlalchemy.orm import Session

from app.database.models import Incident, Alert, User
from app.schemas.incident import IncidentCreate, IncidentUpdate


def create_incident(
    db: Session,
    incident_data: IncidentCreate,
    created_by: int
):
    if incident_data.alert_id is not None:
        alert = db.query(Alert).filter(
            Alert.id == incident_data.alert_id
        ).first()

        if not alert:
            raise ValueError("Related alert not found.")

    if incident_data.assigned_to is not None:
        user = db.query(User).filter(
            User.id == incident_data.assigned_to
        ).first()

        if not user:
            raise ValueError("Assigned user not found.")

    incident = Incident(
        title=incident_data.title,
        description=incident_data.description,
        severity=incident_data.severity,
        status="open",
        alert_id=incident_data.alert_id,
        assigned_to=incident_data.assigned_to,
        created_by=created_by
    )

    try:
        db.add(incident)
        db.commit()
        db.refresh(incident)
        return incident

    except Exception:
        db.rollback()
        raise


def get_incidents(db: Session):
    return (
        db.query(Incident)
        .order_by(Incident.created_at.desc())
        .all()
    )


def get_incident_by_id(db: Session, incident_id: int):
    return (
        db.query(Incident)
        .filter(Incident.id == incident_id)
        .first()
    )


def update_incident(
    db: Session,
    incident: Incident,
    update_data: IncidentUpdate
):
    data = update_data.model_dump(exclude_unset=True)

    if "assigned_to" in data and data["assigned_to"] is not None:
        user = db.query(User).filter(
            User.id == data["assigned_to"]
        ).first()

        if not user:
            raise ValueError("Assigned user not found.")

    for field, value in data.items():
        setattr(incident, field, value)

    try:
        db.commit()
        db.refresh(incident)
        return incident

    except Exception:
        db.rollback()
        raise
