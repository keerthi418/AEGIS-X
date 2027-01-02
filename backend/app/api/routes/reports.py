
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query
)

from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.api.dependencies import (
    get_current_user,
    require_roles
)

from app.database.connection import get_db
from app.database.models import User, ReportHistory

from app.services.report_service import generate_security_summary
from app.services.pdf_report_service import generate_security_pdf

from app.services.report_history_service import (
    save_report_history,
    get_report_history_by_id
)


router = APIRouter(
    prefix="/api/reports",
    tags=["Security Reports"]
)


# 1. JSON Security Summary
@router.get("/security-summary")
def get_security_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        report = generate_security_summary(db)

        report["generated_by"] = current_user.username

        save_report_history(
            db=db,
            report_type="Security Summary",
            file_format="JSON",
            generated_by=current_user.id
        )

        return report

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to generate security summary."
        )


# 2. Download Security Summary as PDF
@router.get("/security-summary/pdf")
def download_security_pdf(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        report_data = generate_security_summary(db)

        report_data["generated_by"] = current_user.username

        pdf_file = generate_security_pdf(report_data)

        save_report_history(
            db=db,
            report_type="Security Summary",
            file_format="PDF",
            generated_by=current_user.id
        )

        return StreamingResponse(
            pdf_file,
            media_type="application/pdf",
            headers={
                "Content-Disposition":
                    'attachment; filename="AEGIS-X_Security_Report.pdf"'
            }
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to generate PDF security report."
        )


# 3. List Report History
# Admin and Analyst only
@router.get("/history")
def list_report_history(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(
        require_roles("admin", "analyst")
    ),
    db: Session = Depends(get_db)
):
    reports = (
        db.query(ReportHistory)
        .order_by(ReportHistory.generated_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    total_reports = db.query(ReportHistory).count()

    return {
        "status": "success",
        "total_reports": total_reports,
        "returned_reports": len(reports),
        "limit": limit,
        "offset": offset,
        "reports": reports
    }


# 4. Get Report History Details
# Admin and Analyst only
@router.get("/history/{report_id}")
def report_history_details(
    report_id: int,
    current_user: User = Depends(
        require_roles("admin", "analyst")
    ),
    db: Session = Depends(get_db)
):
    report = get_report_history_by_id(db, report_id)

    if not report:
        raise HTTPException(
            status_code=404,
            detail="Report history record not found."
        )

    return report
