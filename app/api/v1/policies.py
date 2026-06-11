from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_admin
from app.models.policy import Policy
from app.models.user import User
from app.schemas.policy import PolicyCreate, PolicyRead, PolicyUpdate
from app.services.audit_service import add_audit_log

router = APIRouter()


def get_policy_or_404(db: Session, policy_id: int) -> Policy:
    policy = db.query(Policy).filter(Policy.id == policy_id).first()
    if policy is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Policy not found")
    return policy


@router.post("", response_model=PolicyRead, status_code=201)
def create_policy(
    payload: PolicyCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> Policy:
    if db.query(Policy).filter(Policy.name == payload.name).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Policy already exists")
    policy = Policy(**payload.dict())
    db.add(policy)
    db.flush()
    add_audit_log(
        db,
        actor_username=admin.username,
        action="policy creation",
        target_type="policy",
        target_id=policy.id,
        details=f"Created policy {policy.name}",
    )
    db.commit()
    db.refresh(policy)
    return policy


@router.get("", response_model=list[PolicyRead])
def list_policies(
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> list[Policy]:
    return db.query(Policy).order_by(Policy.id).all()


@router.put("/{policy_id}", response_model=PolicyRead)
def update_policy(
    policy_id: int,
    payload: PolicyUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> Policy:
    policy = get_policy_or_404(db, policy_id)
    for field, value in payload.dict(exclude_unset=True).items():
        setattr(policy, field, value)
    add_audit_log(
        db,
        actor_username=admin.username,
        action="policy update",
        target_type="policy",
        target_id=policy.id,
        details=f"Updated policy {policy.name}",
    )
    db.commit()
    db.refresh(policy)
    return policy
