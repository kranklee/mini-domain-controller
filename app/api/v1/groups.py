from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_admin
from app.models.group import Group
from app.models.user import User
from app.schemas.group import GroupCreate, GroupRead
from app.services.audit_service import add_audit_log

router = APIRouter()


def get_group_or_404(db: Session, group_id: int) -> Group:
    group = db.query(Group).filter(Group.id == group_id).first()
    if group is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Group not found")
    return group


@router.post("", response_model=GroupRead, status_code=201)
def create_group(
    payload: GroupCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> Group:
    if db.query(Group).filter(Group.name == payload.name).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Group already exists")
    group = Group(name=payload.name, description=payload.description)
    db.add(group)
    db.flush()
    add_audit_log(
        db,
        actor_username=admin.username,
        action="group creation",
        target_type="group",
        target_id=group.id,
        details=f"Created group {group.name}",
    )
    db.commit()
    db.refresh(group)
    return group


@router.get("", response_model=list[GroupRead])
def list_groups(
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> list[Group]:
    return db.query(Group).order_by(Group.id).all()


@router.post("/{group_id}/members/{user_id}", response_model=GroupRead)
def add_group_member(
    group_id: int,
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> Group:
    group = get_group_or_404(db, group_id)
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if user not in group.members:
        group.members.append(user)
        add_audit_log(
            db,
            actor_username=admin.username,
            action="membership add",
            target_type="group",
            target_id=group.id,
            details=f"Added {user.username} to {group.name}",
        )
    db.commit()
    db.refresh(group)
    return group


@router.delete("/{group_id}/members/{user_id}", response_model=GroupRead)
def remove_group_member(
    group_id: int,
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> Group:
    group = get_group_or_404(db, group_id)
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if user in group.members:
        group.members.remove(user)
        add_audit_log(
            db,
            actor_username=admin.username,
            action="membership remove",
            target_type="group",
            target_id=group.id,
            details=f"Removed {user.username} from {group.name}",
        )
    db.commit()
    db.refresh(group)
    return group
