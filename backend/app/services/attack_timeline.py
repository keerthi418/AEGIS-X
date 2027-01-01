
from datetime import datetime

from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database.models import Alert


def generate_attack_timeline(
    db: Session,
    limit: int = 100,
    severity: str = None,
    alert_type: str = None,
    username: str = None,
    start_date: datetime = None,
    end_date: datetime = None
):
    query = db.query(Alert)

    if severity:
        query = query.filter(
            Alert.severity == severity.strip().upper()
        )

    if alert_type:
        query = query.filter(
            Alert.alert_type == alert_type.strip().upper()
        )

    if username:
        query = query.filter(
            Alert.username.ilike(f"%{username.strip()}%")
        )

    if start_date:
        query = query.filter(
            Alert.created_at >= start_date
        )

    if end_date:
        query = query.filter(
            Alert.created_at <= end_date
        )

    alerts = (
        query
        .order_by(desc(Alert.created_at))
        .limit(limit)
        .all()
    )

    timeline = []

    for alert in alerts:
        timeline.append({
            "event_id": alert.id,
            "timestamp": (
                alert.created_at.isoformat()
                if alert.created_at else None
            ),
            "event_type": alert.alert_type,
            "severity": alert.severity,
            "username": alert.username,
            "source_ip": alert.source_ip,
            "description": alert.description,
            "recommendation": alert.recommendation,
            "status": alert.status,
            "requires_review": alert.requires_review,
            "is_archived": alert.is_archived
        })

    timeline.sort(
        key=lambda event: event["timestamp"] or ""
    )

    return {
        "status": "success",
        "total_events": len(timeline),
        "filters": {
            "severity": severity,
            "alert_type": alert_type,
            "username": username,
            "start_date": (
                start_date.isoformat() if start_date else None
            ),
            "end_date": (
                end_date.isoformat() if end_date else None
            )
        },
        "timeline": timeline
    }

def get_timeline_statistics(db: Session):
    alerts = db.query(Alert).all()

    severity_counts = {
        "CRITICAL": 0,
        "HIGH": 0,
        "MEDIUM": 0,
        "LOW": 0
    }

    status_counts = {
        "open": 0,
        "investigating": 0,
        "resolved": 0
    }

    event_type_counts = {}

    archived_count = 0
    active_count = 0

    for alert in alerts:
        # Count severity
        severity = (alert.severity or "LOW").upper()

        if severity in severity_counts:
            severity_counts[severity] += 1

        # Count status
        status = (alert.status or "open").lower()

        if status in status_counts:
            status_counts[status] += 1

        # Count event types
        event_type = alert.alert_type or "UNKNOWN"

        event_type_counts[event_type] = (
            event_type_counts.get(event_type, 0) + 1
        )

        # Count archived and active events
        if alert.is_archived:
            archived_count += 1
        else:
            active_count += 1

    return {
        "status": "success",
        "total_events": len(alerts),
        "severity_distribution": severity_counts,
        "event_type_distribution": event_type_counts,
        "status_distribution": status_counts,
        "archive_statistics": {
            "active_events": active_count,
            "archived_events": archived_count
        }
    }
