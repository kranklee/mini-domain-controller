from datetime import datetime

from pydantic import BaseModel, Field


class PolicyCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    value: str
    description: str | None = None


class PolicyUpdate(BaseModel):
    value: str | None = None
    description: str | None = None


class PolicyRead(PolicyCreate):
    id: int
    created_at: datetime

    class Config:
        orm_mode = True
