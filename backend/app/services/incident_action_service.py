
from sqlalchemy.orm import Session

from app.database.models import Incident, IncidentAction
from app.schemas.incident_action import (
    IncidentActionCreate,
    IncidentActionUpdate
)


def create_incident_action(
    db: Session,
    incident_id: int,
    action_data: IncidentActionCreate,
    performed_by: int
):
    incident = (
        db.query(Incident)
        .filter(Incident.id == incident_id)
        .first()
    )

    if not incident:
        raise ValueError("Incident not found.")

    action = IncidentAction(
        incident_id=incident_id,
        action_type=action_data.action_type,
        description=action_data.description,
        status=action_data.status,
        performed_by=performed_by
    )

    try:
        db.add(action)
        db.commit()
        db.refresh(action)
        return action

    except Exception:
        db.rollback()
        raise


def get_incident_actions(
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
        db.query(IncidentAction)
        .filter(IncidentAction.incident_id == incident_id)
        .order_by(IncidentAction.created_at.desc())
        .all()
    )


def update_incident_action(
    db: Session,
    action_id: int,
    update_data: IncidentActionUpdate
):
    action = (
        db.query(IncidentAction)
        .filter(IncidentAction.id == action_id)
        .first()
    )

    if not action:
        raise ValueError("Incident action not found.")

    action.status = update_data.status

    try:
        db.commit()
        db.refresh(action)
        return action

    except Exception:
        db.rollback()
        raise
