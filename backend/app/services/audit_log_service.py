
from sqlalchemy.orm import Session

from app.database.models import AuditLog


def create_audit_log(
    db: Session,
    user_id: int | None,
    action: str,
    resource_type: str,
    description: str,
    resource_id: str | None = None,
    ip_address: str | None = None
):
    audit_log = AuditLog(
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        description=description,
        ip_address=ip_address
    )

    db.add(audit_log)
    db.commit()
    db.refresh(audit_log)

    return audit_log


def get_audit_logs(
    db: Session,
    limit: int = 100,
    offset: int = 0
):
    return (
        db.query(AuditLog)
        .order_by(AuditLog.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )


def get_audit_log_by_id(
    db: Session,
    log_id: int
):
    return (
        db.query(AuditLog)
        .filter(AuditLog.id == log_id)
        .first()
    )
