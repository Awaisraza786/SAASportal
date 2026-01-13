from enum import Enum
from typing import Optional

from pydantic import BaseModel, EmailStr


class Role(str, Enum):
    """Available user roles"""

    ADMIN = "admin"
    MANAGER = "manager"
    USER = "user"


class Token(BaseModel):
    """Token response schema"""

    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Token data stored in JWT"""

    email: Optional[str] = None
    role: Optional[str] = None


class UserCreate(BaseModel):
    """User registration schema"""

    email: EmailStr
    password: str
    full_name: Optional[str] = None
    role: Role = Role.USER


class UserLogin(BaseModel):
    """User login schema"""

    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """User response schema"""

    id: int
    email: str
    full_name: Optional[str] = None
    is_active: bool = True
    role: Role = Role.USER

    class Config:
        from_attributes = True
