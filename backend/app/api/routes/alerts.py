
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query
)

from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.database.connection import get_db
from app.database.models import User, Alert

from app.services.alert_filtering import (
    filter_and_prioritize_alerts
)

router = APIRouter(
    prefix="/api/alerts",
    tags=["Alert Management"]
)


# =====================================
# FILTER ALERTS
# =====================================

@router.get("/filter")
def filter_alerts(
    severity: str | None = Query(default=None),
    alert_type: str | None = Query(default=None),
    search: str | None = Query(default=None, min_length=1),
    include_archived: bool = Query(default=False),

    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        query = db.query(Alert)

        # Hide archived alerts by default
        if not include_archived:
            query = query.filter(
                Alert.is_archived.is_(False)
            )

        database_alerts = (
            query
            .order_by(Alert.created_at.desc())
            .all()
        )

        alerts = [
            {
                "id": alert.id,
                "alert_type": alert.alert_type,
                "severity": alert.severity,
                "username": alert.username,
                "source_ip": alert.source_ip,
                "description": alert.description,
                "recommendation": alert.recommendation,
                "requires_review": alert.requires_review,
                "status": alert.status,
                "is_archived": alert.is_archived,
                "created_at": alert.created_at.isoformat(),
                "uploaded_by": alert.uploaded_by
            }
            for alert in database_alerts
        ]

        result = filter_and_prioritize_alerts(
            alerts=alerts,
            severity=severity,
            alert_type=alert_type,
            search=search
        )

        return {
            "status": "success",
            "message": "Alert filtering completed.",
            "filters": {
                "severity": severity,
                "alert_type": alert_type,
                "search": search,
                "include_archived": include_archived
            },
            "result": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# =====================================
# UPDATE ALERT STATUS
# =====================================

@router.patch("/{alert_id}/status")
def update_alert_status(
    alert_id: int,
    status: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    allowed_statuses = {
        "open",
        "investigating",
        "resolved"
    }

    status = status.strip().lower()

    if status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Invalid alert status."
        )

    alert = db.query(Alert).filter(
        Alert.id == alert_id
    ).first()

    if not alert:
        raise HTTPException(
            status_code=404,
            detail="Alert not found."
        )

    alert.status = status

    db.commit()
    db.refresh(alert)

    return {
        "status": "success",
        "message": "Alert status updated successfully.",
        "alert": {
            "id": alert.id,
            "alert_type": alert.alert_type,
            "severity": alert.severity,
            "status": alert.status
        }
    }


# =====================================
# GET ALERT DETAILS
# =====================================

@router.get("/{alert_id}")
def get_alert_details(
    alert_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    alert = db.query(Alert).filter(
        Alert.id == alert_id
    ).first()

    if not alert:
        raise HTTPException(
            status_code=404,
            detail="Alert not found."
        )

    return {
        "status": "success",
        "message": "Alert details retrieved successfully.",
        "alert": {
            "id": alert.id,
            "alert_type": alert.alert_type,
            "severity": alert.severity,
            "username": alert.username,
            "source_ip": alert.source_ip,
            "description": alert.description,
            "recommendation": alert.recommendation,
            "requires_review": alert.requires_review,
            "status": alert.status,
            "is_archived": alert.is_archived,
            "created_at": alert.created_at.isoformat(),
            "uploaded_by": alert.uploaded_by
        }
    }


# =====================================
# ARCHIVE ALERT
# =====================================

@router.patch("/{alert_id}/archive")
def archive_alert(
    alert_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only administrators can archive alerts."
        )

    alert = db.query(Alert).filter(
        Alert.id == alert_id
    ).first()

    if not alert:
        raise HTTPException(
            status_code=404,
            detail="Alert not found."
        )

    if alert.is_archived:
        raise HTTPException(
            status_code=400,
            detail="Alert is already archived."
        )

    alert.is_archived = True

    db.commit()
    db.refresh(alert)

    return {
        "status": "success",
        "message": "Alert archived successfully.",
        "alert_id": alert.id,
        "is_archived": alert.is_archived
    }
