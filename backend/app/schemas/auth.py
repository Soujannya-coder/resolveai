
from pydantic import BaseModel, EmailStr, Field


class UserRegister(BaseModel):
    organization_name: str = Field(
        ..., min_length=2, max_length=150
    )
    organization_slug: str = Field(
        ..., min_length=2, max_length=100
    )
    full_name: str = Field(
        ..., min_length=2, max_length=150
    )
    email: EmailStr
    password: str = Field(
        ..., min_length=8, max_length=128
    )


class UserLogin(BaseModel):
    organization_slug: str
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: str
    organization_id: str
    full_name: str
    email: EmailStr
    role: str
