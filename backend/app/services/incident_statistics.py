
from sqlalchemy.orm import Session

from app.database.models import Incident, IncidentAction


def get_incident_statistics(db: Session):

    incidents = db.query(Incident).all()
    actions = db.query(IncidentAction).all()

    severity_distribution = {
        "CRITICAL": 0,
        "HIGH": 0,
        "MEDIUM": 0,
        "LOW": 0
    }

    status_distribution = {
        "open": 0,
        "investigating": 0,
        "resolved": 0
    }

    action_distribution = {
        "pending": 0,
        "completed": 0,
        "failed": 0
    }

    for incident in incidents:
        severity = incident.severity.upper()
        status = incident.status.lower()

        if severity in severity_distribution:
            severity_distribution[severity] += 1

        if status in status_distribution:
            status_distribution[status] += 1

    for action in actions:
        status = action.status.lower()

        if status in action_distribution:
            action_distribution[status] += 1

    return {
        "status": "success",
        "total_incidents": len(incidents),
        "severity_distribution": severity_distribution,
        "status_distribution": status_distribution,
        "total_response_actions": len(actions),
        "action_distribution": action_distribution
    }
