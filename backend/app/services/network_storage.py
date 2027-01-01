
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.database.models import NetworkObservation


def save_network_observations(
    db: Session,
    observations: list
):
    saved_count = 0

    try:
        for item in observations:

            observation = NetworkObservation(
                remote_ip=item["remote_ip"],
                remote_port=item["remote_port"],
                local_ip=item.get("local_ip"),
                local_port=item.get("local_port"),
                protocol=item.get("protocol", "UNKNOWN"),
                status=item.get("status", "UNKNOWN"),
                pid=item.get("pid"),
                observed_at=datetime.now(timezone.utc)
            )

            db.add(observation)
            saved_count += 1

        db.commit()

        return {
            "status": "success",
            "saved_observations": saved_count,
            "message": "Network observations saved successfully."
        }

    except Exception:
        db.rollback()
        raise
