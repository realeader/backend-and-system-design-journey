from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# Registration request
class UserRegister(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

    model_config = ConfigDict(extra="forbid")


class UserLogin(BaseModel):
    email: EmailStr
    password: str

    model_config = ConfigDict(extra="forbid")


class UserReplace(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr

    model_config = ConfigDict(extra="forbid")


class UserUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    email: EmailStr | None = None
    password: str | None = Field(default=None, min_length=8, max_length=128)

    model_config = ConfigDict(extra="forbid")

    
# Partial update using PATCH
class UserUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    email: EmailStr | None = None
    password: str | None = Field(default=None, min_length=8, max_length=128)


# User response
class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    is_admin: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# JWT response
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"