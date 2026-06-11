from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user, require_admin
from app.models.device import Device
from app.models.user import User
from app.schemas.device import DeviceCreate, DeviceRead, DeviceUpdate
from app.services.audit_service import add_audit_log

router = APIRouter()


def get_device_or_404(db: Session, device_id: int) -> Device:
    device = db.query(Device).filter(Device.id == device_id).first()
    if device is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
    return device


@router.post("", response_model=DeviceRead, status_code=201)
def create_device(
    payload: DeviceCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> Device:
    if db.query(Device).filter(Device.hostname == payload.hostname).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Device already exists")
    if payload.owner_user_id and not db.query(User).filter(User.id == payload.owner_user_id).first():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Owner user not found")
    device = Device(**payload.dict())
    db.add(device)
    db.flush()
    add_audit_log(
        db,
        actor_username=admin.username,
        action="device creation",
        target_type="device",
        target_id=device.id,
        details=f"Created device {device.hostname}",
    )
    db.commit()
    db.refresh(device)
    return device


@router.get("", response_model=list[DeviceRead])
def list_devices(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Device]:
    query = db.query(Device).order_by(Device.id)
    if current_user.role != "admin":
        query = query.filter(Device.owner_user_id == current_user.id)
    return query.all()


@router.get("/{device_id}", response_model=DeviceRead)
def read_device(
    device_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Device:
    device = get_device_or_404(db, device_id)
    if current_user.role != "admin" and device.owner_user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    return device


@router.put("/{device_id}", response_model=DeviceRead)
def update_device(
    device_id: int,
    payload: DeviceUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> Device:
    device = get_device_or_404(db, device_id)
    update_data = payload.dict(exclude_unset=True)
    owner_user_id = update_data.get("owner_user_id")
    if owner_user_id and not db.query(User).filter(User.id == owner_user_id).first():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Owner user not found")
    for field, value in update_data.items():
        setattr(device, field, value)
    add_audit_log(
        db,
        actor_username=admin.username,
        action="device update",
        target_type="device",
        target_id=device.id,
        details=f"Updated device {device.hostname}",
    )
    db.commit()
    db.refresh(device)
    return device


@router.delete("/{device_id}", status_code=204)
def delete_device(
    device_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> None:
    device = get_device_or_404(db, device_id)
    add_audit_log(
        db,
        actor_username=admin.username,
        action="device deletion",
        target_type="device",
        target_id=device.id,
        details=f"Deleted device {device.hostname}",
    )
    db.delete(device)
    db.commit()
    return None
