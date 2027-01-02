
from sqlalchemy.orm import Session

from app.database.models import ReportHistory


def save_report_history(
    db: Session,
    report_type: str,
    file_format: str,
    generated_by: int
):
    report = ReportHistory(
        report_type=report_type,
        file_format=file_format,
        generated_by=generated_by
    )

    db.add(report)
    db.commit()
    db.refresh(report)

    return report


def get_report_history(db: Session, limit: int = 100):

    return (
        db.query(ReportHistory)
        .order_by(ReportHistory.generated_at.desc())
        .limit(limit)
        .all()
    )


def get_report_history_by_id(
    db: Session,
    report_id: int
):
    return (
        db.query(ReportHistory)
        .filter(ReportHistory.id == report_id)
        .first()
    )
