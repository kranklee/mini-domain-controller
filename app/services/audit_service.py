from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog


def add_audit_log(
    db: Session,
    *,
    actor_username: str | None,
    action: str,
    target_type: str,
    target_id: int | None = None,
    details: str | None = None,
) -> AuditLog:
    audit_log = AuditLog(
        actor_username=actor_username,
        action=action,
        target_type=target_type,
        target_id=target_id,
        details=details,
    )
    db.add(audit_log)
    return audit_log
