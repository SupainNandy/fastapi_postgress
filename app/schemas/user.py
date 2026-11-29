from datetime import datetime
from pydantic import BaseModel, EmailStr, Field

class UserCreateRequestDto(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, description="Username of the user")
    email: EmailStr = Field(..., description="Valid email address")
    password: str = Field(..., min_length=6, description="Password (at least 6 characters)")


class UserUpdateRequestDto(BaseModel):
    username: str | None = Field(default=None, min_length=3, max_length=50)
    email: EmailStr | None = Field(default=None)
    password: str | None = Field(default=None, min_length=6)


class UserResponseDto(BaseModel):
    id: int
    username: str
    email: str
    created_at: datetime

    model_config = {
        "from_attributes": True
    }


class LoginRequest(BaseModel):
    email: EmailStr = Field(..., description="Email id of user")
    password: str = Field(..., description="Password of the user")


class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str | None = None
    token_type: str = "bearer"
    user: UserResponseDto

    model_config = {
        "from_attributes": True
    }


class RefreshTokenRequest(BaseModel):
    refresh_token: str
