
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.database.connection import get_db
from app.database.models import Device, User
from app.schemas.device import (
    DeviceCreate,
    DeviceUpdate,
    DeviceResponse
)
from app.api.dependencies import get_current_user, require_roles
from app.services.audit_log_service import create_audit_log


router = APIRouter(
    prefix="/api/devices",
    tags=["Device Inventory"]
)


# Register a new device - Admin only
@router.post("/", response_model=DeviceResponse, status_code=201)
def register_device(
    device_data: DeviceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin"))
):
    existing = db.query(Device).filter(
        or_(
            Device.hostname == device_data.hostname,
            Device.ip_address == str(device_data.ip_address)
        )
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Device hostname or IP address already exists"
        )

    device = Device(
        hostname=device_data.hostname,
        ip_address=str(device_data.ip_address),
        operating_system=device_data.operating_system,
        device_type=device_data.device_type,
        description=device_data.description,
        status="unknown",
        agent_installed=False,
        registered_by=current_user.id
    )

    db.add(device)
    db.commit()
    db.refresh(device)

    create_audit_log(
        db=db,
        user_id=current_user.id,
        action="DEVICE_REGISTERED",
        resource_type="DEVICE",
        resource_id=str(device.id),
        description=f"Device '{device.hostname}' registered successfully."
    )

    return device


# List and search devices - Authenticated users
@router.get("/", response_model=list[DeviceResponse])
def list_devices(
    search: str | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Device)

    if search:
        search_value = f"%{search}%"
        query = query.filter(
            or_(
                Device.hostname.ilike(search_value),
                Device.ip_address.ilike(search_value),
                Device.operating_system.ilike(search_value)
            )
        )

    return query.order_by(Device.id.desc()).all()


# Device statistics
@router.get("/statistics")
def device_statistics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    total = db.query(Device).count()

    online = db.query(Device).filter(
        Device.status == "online"
    ).count()

    offline = db.query(Device).filter(
        Device.status == "offline"
    ).count()

    unknown = db.query(Device).filter(
        Device.status == "unknown"
    ).count()

    agent_installed = db.query(Device).filter(
        Device.agent_installed.is_(True)
    ).count()

    return {
        "total_devices": total,
        "online_devices": online,
        "offline_devices": offline,
        "unknown_devices": unknown,
        "agent_installed": agent_installed,
        "agent_not_installed": total - agent_installed
    }


# Get one device
@router.get("/{device_id}", response_model=DeviceResponse)
def get_device(
    device_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    device = db.query(Device).filter(
        Device.id == device_id
    ).first()

    if not device:
        raise HTTPException(
            status_code=404,
            detail="Device not found"
        )

    return device


# Update device - Admin only
@router.patch("/{device_id}", response_model=DeviceResponse)
def update_device(
    device_id: int,
    device_data: DeviceUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin"))
):
    device = db.query(Device).filter(
        Device.id == device_id
    ).first()

    if not device:
        raise HTTPException(
            status_code=404,
            detail="Device not found"
        )

    updates = device_data.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="No update fields provided."
        )

    if "ip_address" in updates and updates["ip_address"] is not None:
        updates["ip_address"] = str(updates["ip_address"])

    if "hostname" in updates or "ip_address" in updates:
        hostname = updates.get("hostname", device.hostname)
        ip_address = updates.get("ip_address", device.ip_address)

        duplicate = db.query(Device).filter(
            Device.id != device_id,
            or_(
                Device.hostname == hostname,
                Device.ip_address == ip_address
            )
        ).first()

        if duplicate:
            raise HTTPException(
                status_code=409,
                detail="Another device already uses this hostname or IP"
            )

    changed_fields = []

    for field, value in updates.items():
        if getattr(device, field) != value:
            setattr(device, field, value)
            changed_fields.append(field)

    if not changed_fields:
        return device

    db.commit()
    db.refresh(device)

    create_audit_log(
        db=db,
        user_id=current_user.id,
        action="DEVICE_UPDATED",
        resource_type="DEVICE",
        resource_id=str(device.id),
        description=(
            f"Device '{device.hostname}' updated. "
            f"Changed fields: {', '.join(changed_fields)}."
        )
    )

    return device


# Delete device - Admin only
@router.delete("/{device_id}")
def delete_device(
    device_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin"))
):
    device = db.query(Device).filter(
        Device.id == device_id
    ).first()

    if not device:
        raise HTTPException(
            status_code=404,
            detail="Device not found"
        )

    deleted_hostname = device.hostname

    db.delete(device)
    db.commit()

    create_audit_log(
        db=db,
        user_id=current_user.id,
        action="DEVICE_DELETED",
        resource_type="DEVICE",
        resource_id=str(device_id),
        description=f"Device '{deleted_hostname}' removed from inventory."
    )

    return {
        "message": "Device removed from inventory",
        "device_id": device_id
    }
