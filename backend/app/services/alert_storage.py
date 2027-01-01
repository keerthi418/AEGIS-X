
from sqlalchemy.orm import Session

from app.database.models import Alert


def save_alerts(
    db: Session,
    alerts: list,
    uploaded_by: int
):
    """
    Save detected security alerts into the database.
    """

    saved_alerts = []

    try:
        for item in alerts:

            alert = Alert(
                alert_type=item.get(
                    "alert_type", "UNKNOWN"
                ),
                severity=item.get(
                    "severity", "LOW"
                ),
                username=item.get("username"),
                source_ip=item.get("source_ip"),
                description=item.get(
                    "description", "No description available"
                ),
                recommendation=item.get("recommendation"),
                requires_review=item.get(
                    "requires_review", False
                ),
                status="open",
                uploaded_by=uploaded_by
            )

            db.add(alert)
            saved_alerts.append(alert)

        db.commit()

        for alert in saved_alerts:
            db.refresh(alert)

        return saved_alerts

    except Exception:
        db.rollback()
        raise
