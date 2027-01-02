
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.dependencies import require_roles
from app.database.connection import get_db
from app.database.models import User
from app.schemas.audit_log import AuditLogResponse

from app.services.audit_log_service import (
    get_audit_logs,
    get_audit_log_by_id
)

router = APIRouter(
    prefix="/api/audit-logs",
    tags=["Audit Logs"]
)


@router.get(
    "/",
    response_model=list[AuditLogResponse]
)
def list_audit_logs(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(
        require_roles("admin", "analyst")
    ),
    db: Session = Depends(get_db)
):
    logs = get_audit_logs(
        db=db,
        limit=limit,
        offset=offset
    )

    return logs


@router.get(
    "/{log_id}",
    response_model=AuditLogResponse
)
def audit_log_details(
    log_id: int,
    current_user: User = Depends(
        require_roles("admin", "analyst")
    ),
    db: Session = Depends(get_db)
):
    log = get_audit_log_by_id(
        db=db,
        log_id=log_id
    )

    if not log:
        raise HTTPException(
            status_code=404,
            detail="Audit log not found."
        )

    return log
