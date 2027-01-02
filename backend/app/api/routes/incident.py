
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_roles
from app.database.connection import get_db
from app.database.models import User

from app.schemas.incident import (
    IncidentCreate,
    IncidentUpdate,
    IncidentResponse
)

from app.services.incident_service import (
    create_incident,
    get_incidents,
    get_incident_by_id,
    update_incident
)

from app.services.incident_statistics import get_incident_statistics


router = APIRouter(
    prefix="/api/incidents",
    tags=["Incident Response"]
)


# 1. Create Incident
@router.post("/", response_model=IncidentResponse)
def create_new_incident(
    incident_data: IncidentCreate,
    current_user: User = Depends(
        require_roles("admin", "analyst")
    ),
    db: Session = Depends(get_db)
):
    try:
        return create_incident(
            db=db,
            incident_data=incident_data,
            created_by=current_user.id
        )
    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )


# 2. List All Incidents
@router.get("/", response_model=list[IncidentResponse])
def list_incidents(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return get_incidents(db)


# 3. Incident Statistics
@router.get("/statistics")
def incident_statistics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    result = get_incident_statistics(db)
    result["requested_by"] = current_user.username

    return result


# 4. Get Incident Details
@router.get("/{incident_id}", response_model=IncidentResponse)
def incident_details(
    incident_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    incident = get_incident_by_id(db, incident_id)

    if not incident:
        raise HTTPException(
            status_code=404,
            detail="Incident not found."
        )

    return incident


# 5. Update Incident
@router.patch("/{incident_id}", response_model=IncidentResponse)
def modify_incident(
    incident_id: int,
    update_data: IncidentUpdate,
    current_user: User = Depends(
        require_roles("admin", "analyst")
    ),
    db: Session = Depends(get_db)
):
    incident = get_incident_by_id(db, incident_id)

    if not incident:
        raise HTTPException(
            status_code=404,
            detail="Incident not found."
        )

    try:
        return update_incident(
            db=db,
            incident=incident,
            update_data=update_data
        )
    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )
