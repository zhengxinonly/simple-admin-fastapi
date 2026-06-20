from typing import Optional
from pydantic import BaseModel, Field, model_validator
from typing_extensions import Self


class UserTreeOption(BaseModel):
    label: str
    value: int


class UserResponse(BaseModel):
    id: int
    username: str
    mobile: str
    email: Optional[str] = None
    avatar: Optional[str] = None
    enable: bool
    create_at: Optional[str] = None
    role_ids: list[int] = Field(default_factory=list)
    department_ids: list[int] = Field(default_factory=list)


class UserCreateRequest(BaseModel):
    mobile: str = Field(..., min_length=1, max_length=32, description="手机号码")
    password: str = Field(..., min_length=1, max_length=255, description="登录密码")
    username: Optional[str] = Field(
        None, min_length=1, max_length=128, description="登录名"
    )
    email: Optional[str] = Field(None, max_length=64, description="邮箱")
    avatar: Optional[str] = Field(None, description="头像地址")
    enable: bool = Field(default=True, description="是否启用")

    @model_validator(mode="after")
    def fill_username(self) -> Self:
        if not self.username:
            self.username = self.mobile
        return self


class UserUpdateRequest(BaseModel):
    id: int = Field(..., gt=0, description="用户 ID")
    mobile: Optional[str] = Field(None, min_length=1, max_length=32, description="手机号码")
    password: Optional[str] = Field(None, min_length=1, max_length=255, description="登录密码")
    username: Optional[str] = Field(
        None, min_length=1, max_length=128, description="登录名"
    )
    email: Optional[str] = Field(None, max_length=64, description="邮箱")
    avatar: Optional[str] = Field(None, description="头像地址")
    enable: Optional[bool] = Field(None, description="是否启用")


class SignupRequest(BaseModel):
    mobile: Optional[str] = Field(None, min_length=1, max_length=32, description="手机号码")
    phone: Optional[str] = Field(None, min_length=1, max_length=32, description="手机号码(兼容旧版本)")
    password: str = Field(..., min_length=1, max_length=255, description="登录密码")
    username: Optional[str] = Field(None, min_length=1, max_length=128, description="登录名")
    email: Optional[str] = Field(None, max_length=64, description="邮箱")
    avatar: Optional[str] = Field(None, description="头像地址")
    enable: Optional[bool] = Field(None, description="是否启用")

    @model_validator(mode='after')
    def check_mobile_or_phone(self) -> Self:
        if not self.mobile and not self.phone:
            raise ValueError('Either mobile or phone must be provided')

        # Set mobile to phone if mobile is not provided
        if not self.mobile and self.phone:
            self.mobile = self.phone

        # Ensure username is set (required by database)
        if not self.username:
            # Use mobile as username if not provided
            self.username = self.mobile

        return self
