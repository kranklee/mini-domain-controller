from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UserBase(BaseModel):
    username: str = Field(min_length=3, max_length=100)
    email: EmailStr


class UserCreate(UserBase):
    password: str = Field(min_length=8)
    role: str = "user"
    is_active: bool = True


class UserUpdate(BaseModel):
    email: EmailStr | None = None
    password: str | None = Field(default=None, min_length=8)
    role: str | None = None
    is_active: bool | None = None
    is_locked: bool | None = None


class UserRead(UserBase):
    id: int
    role: str
    is_active: bool
    is_locked: bool
    failed_login_attempts: int
    created_at: datetime

    class Config:
        orm_mode = True
