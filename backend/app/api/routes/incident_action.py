
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import require_roles
from app.database.connection import get_db
from app.database.models import User
from app.schemas.incident_action import (
    IncidentActionCreate,
    IncidentActionUpdate,
    IncidentActionResponse
)
from app.services.incident_action_service import (
    create_incident_action,
    get_incident_actions,
    update_incident_action
)

router = APIRouter(
    prefix="/api/incidents",
    tags=["Incident Actions"]
)


@router.post(
    "/{incident_id}/actions",
    response_model=IncidentActionResponse
)
def add_incident_action(
    incident_id: int,
    action_data: IncidentActionCreate,
    current_user: User = Depends(
        require_roles("admin", "analyst")
    ),
    db: Session = Depends(get_db)
):
    try:
        return create_incident_action(
            db=db,
            incident_id=incident_id,
            action_data=action_data,
            performed_by=current_user.id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )


@router.get(
    "/{incident_id}/actions",
    response_model=list[IncidentActionResponse]
)
def list_incident_actions(
    incident_id: int,
    current_user: User = Depends(
        require_roles("admin", "analyst", "viewer")
    ),
    db: Session = Depends(get_db)
):
    try:
        return get_incident_actions(
            db=db,
            incident_id=incident_id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )


@router.patch(
    "/actions/{action_id}",
    response_model=IncidentActionResponse
)
def modify_incident_action(
    action_id: int,
    update_data: IncidentActionUpdate,
    current_user: User = Depends(
        require_roles("admin", "analyst")
    ),
    db: Session = Depends(get_db)
):
    try:
        return update_incident_action(
            db=db,
            action_id=action_id,
            update_data=update_data
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )
