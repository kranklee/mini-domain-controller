from datetime import datetime

from pydantic import BaseModel


class AuditLogRead(BaseModel):
    id: int
    actor_username: str | None
    action: str
    target_type: str
    target_id: int | None
    details: str | None
    created_at: datetime

    class Config:
        orm_mode = True
