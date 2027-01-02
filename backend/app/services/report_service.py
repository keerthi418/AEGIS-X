
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database.models import (
    Alert,
    Incident,
    Device,
    InvestigationHistory,
    NetworkObservation
)


def generate_security_summary(db: Session):

    # 1. Alert Statistics
    total_alerts = db.query(Alert).count()

    alert_severity = {
        "CRITICAL": 0,
        "HIGH": 0,
        "MEDIUM": 0,
        "LOW": 0
    }

    alert_results = (
        db.query(Alert.severity, func.count(Alert.id))
        .group_by(Alert.severity)
        .all()
    )

    for severity, count in alert_results:
        if severity and severity.upper() in alert_severity:
            alert_severity[severity.upper()] = count

    # 2. Incident Statistics
    total_incidents = db.query(Incident).count()

    incident_status = {
        "open": 0,
        "investigating": 0,
        "resolved": 0
    }

    incident_results = (
        db.query(Incident.status, func.count(Incident.id))
        .group_by(Incident.status)
        .all()
    )

    for status, count in incident_results:
        if status and status.lower() in incident_status:
            incident_status[status.lower()] = count

    # 3. Device Statistics
    total_devices = db.query(Device).count()

    device_status = {
        "online": 0,
        "offline": 0,
        "unknown": 0
    }

    device_results = (
        db.query(Device.status, func.count(Device.id))
        .group_by(Device.status)
        .all()
    )

    for status, count in device_results:
        if status and status.lower() in device_status:
            device_status[status.lower()] = count

    # 4. Investigation Statistics
    total_investigations = (
        db.query(InvestigationHistory).count()
    )

    # 5. Network Monitoring Statistics
    total_network_observations = (
        db.query(NetworkObservation).count()
    )

    return {
        "status": "success",
        "report_type": "AEGIS-X Security Summary",

        "alerts": {
            "total_alerts": total_alerts,
            "severity_distribution": alert_severity
        },

        "incidents": {
            "total_incidents": total_incidents,
            "status_distribution": incident_status
        },

        "devices": {
            "total_devices": total_devices,
            "status_distribution": device_status
        },

        "investigations": {
            "total_investigations": total_investigations
        },

        "network_monitoring": {
            "total_observations": total_network_observations
        }
    }
