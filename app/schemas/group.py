from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.user import UserRead


class GroupCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    description: str | None = None


class GroupRead(GroupCreate):
    id: int
    created_at: datetime
    members: list[UserRead] = []

    class Config:
        orm_mode = True
