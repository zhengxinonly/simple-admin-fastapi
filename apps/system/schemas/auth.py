from typing import Optional

from pydantic import BaseModel, Field

from .user import UserResponse


class LoginRequest(BaseModel):
    mobile: str = Field(..., min_length=1, description="手机号码")
    password: str = Field(..., min_length=1, description="密码")


class ChangePasswordRequest(BaseModel):
    old_password: str = Field(..., min_length=1, description="旧密码")
    new_password: str = Field(..., min_length=1, description="新密码")


class RefreshTokenRequest(BaseModel):
    refresh_token: Optional[str] = Field(default=None, description="刷新令牌")


class AuthUserResponse(UserResponse):
    role_name: list[str] = Field(default_factory=list)
    role_code: list[str] = Field(default_factory=list)
    permission_codes: list[str] = Field(default_factory=list)


class AuthLoginResponse(AuthUserResponse):
    access_token: str
    refresh_token: str


class OAuthLoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    refresh_token: Optional[str] = None
    user_info: Optional[AuthUserResponse] = None


class RefreshTokenResponse(BaseModel):
    access_token: str
