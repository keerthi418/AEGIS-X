
from datetime import datetime, timezone, timedelta

from sqlalchemy.orm import Session

from app.database.models import NetworkObservation, Alert
from app.services.port_scan_detection import detect_port_scanning


def detect_port_scanning_from_history(
    db: Session,
    requested_by: int,
    port_threshold: int = 5,
    time_window_seconds: int = 60
):
    cutoff_time = datetime.now(timezone.utc) - timedelta(
        seconds=time_window_seconds
    )

    observations = (
        db.query(NetworkObservation)
        .order_by(NetworkObservation.observed_at.asc())
        .limit(10000)
        .all()
    )

    recent_observations = []

    for item in observations:
        observed_at = item.observed_at

        if observed_at.tzinfo is None:
            observed_at = observed_at.replace(
                tzinfo=timezone.utc
            )

        if observed_at < cutoff_time:
            continue

        recent_observations.append({
            "remote_ip": item.remote_ip,
            "local_port": item.local_port,
            "timestamp": observed_at.isoformat(),
            "status": item.status
        })

    result = detect_port_scanning(
        recent_observations,
        port_threshold=port_threshold,
        time_window_seconds=time_window_seconds
    )

    saved_alerts = []

    try:
        for item in result["alerts"]:
            existing = (
                db.query(Alert)
                .filter(
                    Alert.alert_type == item["alert_type"],
                    Alert.source_ip == item["remote_ip"],
                    Alert.status.in_(["open", "investigating"]),
                    Alert.is_archived.is_(False)
                )
                .first()
            )

            if existing:
                continue

            alert = Alert(
                alert_type=item["alert_type"],
                severity=item["severity"],
                source_ip=item["remote_ip"],
                description=item["description"],
                recommendation=(
                    "Review connection observations, verify the remote "
                    "source, and investigate affected local ports."
                ),
                requires_review=True,
                status="open",
                uploaded_by=requested_by
            )

            db.add(alert)
            saved_alerts.append(alert)

        db.commit()

    except Exception:
        db.rollback()
        raise

    return {
        **result,
        "observations_analyzed": len(recent_observations),
        "saved_alerts": len(saved_alerts),
        "time_window_seconds": time_window_seconds,
        "note": "Possible port-scanning indicators require analyst review."
    }
