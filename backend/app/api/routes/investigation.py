
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.database.connection import get_db
from app.database.models import User, InvestigationHistory
from app.services.ai_investigation import investigate_alert

router = APIRouter(
    prefix="/api/investigation",
    tags=["AI Investigation"]
)

@router.get("/history")
def get_investigation_history(
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    history_records = (
        db.query(InvestigationHistory)
        .filter(
            InvestigationHistory.requested_by == current_user.id
        )
        .order_by(InvestigationHistory.created_at.desc())
        .limit(limit)
        .all()
    )

    return {
        "status": "success",
        "total_records": len(history_records),
        "requested_by": current_user.username,
        "history": [
            {
                "history_id": item.id,
                "alert_id": item.alert_id,
                "risk_level": item.risk_level,
                "created_at": item.created_at.isoformat(),
                "report": item.report_data
            }
            for item in history_records
        ]
    }


@router.get("/{alert_id}")
def investigate_security_alert(
    alert_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        result = investigate_alert(
            db=db,
            alert_id=alert_id
        )

        result["requested_by"] = current_user.username

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Investigation failed."
        )



@router.get("/{alert_id}/report")
def download_investigation_report(
    alert_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        result = investigate_alert(
            db=db,
            alert_id=alert_id
        )

        result["requested_by"] = current_user.username

        investigation_data = result["investigation"]

        history = InvestigationHistory(
            alert_id=alert_id,
            requested_by=current_user.id,
            risk_level=investigation_data["risk_assessment"]["risk_level"],
            report_data=result
        )

        db.add(history)
        db.commit()
        db.refresh(history)

        return JSONResponse(
            content=result,
            headers={
                "Content-Disposition": (
                    f'attachment; filename="AEGIS-X-investigation-{alert_id}.json"'
                )
            }
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Investigation report generation failed."
        )

@router.get("/history/{history_id}")
def get_investigation_history_detail(
    history_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    history = (
        db.query(InvestigationHistory)
        .filter(
            InvestigationHistory.id == history_id,
            InvestigationHistory.requested_by == current_user.id
        )
        .first()
    )

    if not history:
        raise HTTPException(
            status_code=404,
            detail="Investigation history not found."
        )

    return {
        "status": "success",
        "history_id": history.id,
        "alert_id": history.alert_id,
        "risk_level": history.risk_level,
        "created_at": history.created_at.isoformat(),
        "report": history.report_data
    }
