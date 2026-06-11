from datetime import datetime

from pydantic import BaseModel, Field


class DeviceCreate(BaseModel):
    hostname: str = Field(min_length=2, max_length=100)
    ip_address: str
    owner_user_id: int | None = None
    status: str = "active"


class DeviceUpdate(BaseModel):
    hostname: str | None = Field(default=None, min_length=2, max_length=100)
    ip_address: str | None = None
    owner_user_id: int | None = None
    status: str | None = None


class DeviceRead(BaseModel):
    id: int
    hostname: str
    ip_address: str
    owner_user_id: int | None
    status: str
    created_at: datetime

    class Config:
        orm_mode = True
