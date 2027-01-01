
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.database.connection import get_db
from app.database.models import User
from app.services.attack_timeline import generate_attack_timeline
from app.services.attack_timeline import get_timeline_statistics

router = APIRouter(
    prefix="/api/timeline",
    tags=["Attack Timeline"]
)


@router.get("/")
def get_attack_timeline(
    limit: int = Query(default=100, ge=1, le=1000),
    severity: str = None,
    alert_type: str = None,
    username: str = None,
    start_date: datetime = None,
    end_date: datetime = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if severity and severity.upper() not in {
        "CRITICAL", "HIGH", "MEDIUM", "LOW"
    }:
        raise HTTPException(
            status_code=400,
            detail="Invalid severity filter."
        )

    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=400,
            detail="Start date must be before end date."
        )

    try:
        result = generate_attack_timeline(
            db=db,
            limit=limit,
            severity=severity,
            alert_type=alert_type,
            username=username,
            start_date=start_date,
            end_date=end_date
        )

        return {
            "requested_by": current_user.username,
            **result
        }

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid timeline filter value."
        )
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to generate attack timeline."
        )
@router.get("/statistics")
def get_attack_timeline_statistics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        result = get_timeline_statistics(db)

        return {
            "requested_by": current_user.username,
            **result
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to generate timeline statistics."
        )