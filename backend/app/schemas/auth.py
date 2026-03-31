from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class AccountSetupRequest(BaseModel):
    nickname: str = Field(min_length=2, max_length=50)
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    password: str = Field(min_length=8, max_length=128)


class ChangeNicknameRequest(BaseModel):
    nickname: str = Field(min_length=2, max_length=50)


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(min_length=8, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)


class UserProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nickname: str
    created_at: datetime
    updated_at: datetime


class AuthStateResponse(BaseModel):
    needs_setup: bool
    is_authenticated: bool
    nickname: str | None = None
