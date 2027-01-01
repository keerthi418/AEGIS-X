
from fastapi import APIRouter, Depends, HTTPException

from app.api.dependencies import get_current_user
from app.database.models import User

from app.services.network_monitor import get_network_connections
from app.services.network_detection import detect_unusual_remote_ports
from app.services.network_history import collect_connection_history
from app.services.port_scan_detection import detect_port_scanning
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.services.network_storage import save_network_observations
from app.services.network_history_detection import (
    detect_port_scanning_from_history
)
router = APIRouter(
    prefix="/api/network",
    tags=["Network Monitoring"]
)


@router.get("/connections")
def list_network_connections(
    current_user: User = Depends(get_current_user)
):
    try:
        result = get_network_connections()

        return {
            "status": "success",
            "requested_by": current_user.username,
            "network_data": result
        }

    except PermissionError as error:
        raise HTTPException(status_code=403, detail=str(error))

    except RuntimeError as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.get("/threats")
def detect_network_threats(
    current_user: User = Depends(get_current_user)
):
    try:
        network_data = get_network_connections()

        detection_result = detect_unusual_remote_ports(
            network_data["connections"]
        )

        return {
            "status": "success",
            "requested_by": current_user.username,
            "network_monitoring": {
                "total_connections": network_data["total_connections"]
            },
            "threat_detection": detection_result
        }

    except PermissionError as error:
        raise HTTPException(status_code=403, detail=str(error))

    except RuntimeError as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.get("/port-scan")
def detect_port_scan(
    current_user: User = Depends(get_current_user)
):
    try:
        network_data = get_network_connections()

        history = collect_connection_history(
            network_data["connections"]
        )

        detection_result = detect_port_scanning(
            history["observations"]
        )

        return {
            "status": "success",
            "requested_by": current_user.username,
            "network_monitoring": {
                "total_connections": network_data["total_connections"],
                "total_observations": history["total_observations"]
            },
            "threat_detection": detection_result,
            "note": (
                "This endpoint analyses one connection snapshot. "
                "Reliable port-scan detection requires observations "
                "collected across multiple snapshots over time."
            )
        }

    except PermissionError as error:
        raise HTTPException(status_code=403, detail=str(error))

    except RuntimeError as error:
        raise HTTPException(status_code=500, detail=str(error))

@router.post("/history/collect")
def collect_network_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        network_data = get_network_connections()

        history = collect_connection_history(
            network_data["connections"]
        )

        storage_result = save_network_observations(
            db=db,
            observations=history["observations"]
        )

        return {
            "status": "success",
            "requested_by": current_user.username,
            "network_monitoring": {
                "total_connections": network_data["total_connections"],
                "total_observations": history["total_observations"]
            },
            "storage": storage_result
        }

    except PermissionError as error:
        raise HTTPException(status_code=403, detail=str(error))

    except RuntimeError as error:
        raise HTTPException(status_code=500, detail=str(error))

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to collect or store network history."
        )

from sqlalchemy import desc

from app.database.models import NetworkObservation


@router.get("/history")
def get_network_history(
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if limit < 1 or limit > 1000:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 1000."
        )

    observations = (
        db.query(NetworkObservation)
        .order_by(desc(NetworkObservation.observed_at))
        .limit(limit)
        .all()
    )

    return {
        "status": "success",
        "requested_by": current_user.username,
        "total_observations": len(observations),
        "observations": [
            {
                "id": item.id,
                "remote_ip": item.remote_ip,
                "remote_port": item.remote_port,
                "local_ip": item.local_ip,
                "local_port": item.local_port,
                "protocol": item.protocol,
                "status": item.status,
                "pid": item.pid,
                "observed_at": item.observed_at.isoformat()
            }
            for item in observations
        ]
    }
@router.get("/history/threats")
def detect_historical_network_threats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        result = detect_port_scanning_from_history(
    db=db,
    requested_by=current_user.id,
    port_threshold=5,
    time_window_seconds=60
        )

        return {
            "status": "success",
            "requested_by": current_user.username,
            "detection": result
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Historical network threat detection failed."
        )