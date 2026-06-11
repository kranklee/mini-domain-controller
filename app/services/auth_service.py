from datetime import timedelta

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import create_access_token, get_password_hash, verify_password
from app.models.user import User
from app.schemas.auth import LoginRequest, RegisterRequest
from app.services.audit_service import add_audit_log

LOCKOUT_THRESHOLD = 5


def register_user(db: Session, payload: RegisterRequest) -> User:
    existing_user = (
        db.query(User)
        .filter((User.username == payload.username) | (User.email == payload.email))
        .first()
    )
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username or email already registered",
        )

    role = "admin" if db.query(User).count() == 0 else "user"
    user = User(
        username=payload.username,
        email=payload.email,
        hashed_password=get_password_hash(payload.password),
        role=role,
    )
    db.add(user)
    db.flush()
    add_audit_log(
        db,
        actor_username=payload.username,
        action="user registration",
        target_type="user",
        target_id=user.id,
        details=f"Registered user with role {role}",
    )
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, payload: LoginRequest) -> str:
    user = db.query(User).filter(User.username == payload.username).first()
    if user is None:
        add_audit_log(
            db,
            actor_username=payload.username,
            action="failed login",
            target_type="user",
            details="Unknown username",
        )
        db.commit()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    if user.is_locked:
        add_audit_log(
            db,
            actor_username=user.username,
            action="failed login",
            target_type="user",
            target_id=user.id,
            details="Account is locked",
        )
        db.commit()
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is locked")

    if not verify_password(payload.password, user.hashed_password):
        user.failed_login_attempts += 1
        add_audit_log(
            db,
            actor_username=user.username,
            action="failed login",
            target_type="user",
            target_id=user.id,
            details=f"Failed attempt {user.failed_login_attempts}",
        )
        if user.failed_login_attempts >= LOCKOUT_THRESHOLD:
            user.is_locked = True
            add_audit_log(
                db,
                actor_username=user.username,
                action="account lockout",
                target_type="user",
                target_id=user.id,
                details="Account locked after repeated failed login attempts",
            )
        db.commit()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    user.failed_login_attempts = 0
    add_audit_log(
        db,
        actor_username=user.username,
        action="successful login",
        target_type="user",
        target_id=user.id,
        details="User logged in successfully",
    )
    db.commit()
    expires = timedelta(minutes=get_settings().access_token_expire_minutes)
    return create_access_token(subject=user.username, expires_delta=expires)
