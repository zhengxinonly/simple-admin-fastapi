from datetime import datetime, timezone
from typing import Optional

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from apps.core.config import get_settings, Settings
from apps.core.extensions.db import get_db
from apps.system.orms import UserORM

settings: Settings = get_settings()

# OAuth2 配置
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login_oauth")


def create_access_token(user: UserORM) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user.id),
        "iat": int(now.timestamp()),
        "exp": int(now.timestamp() + settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def create_refresh_token(user: UserORM) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user.id),
        "iat": int(now.timestamp()),
        "exp": int(now.timestamp() + settings.ACCESS_TOKEN_EXPIRE_MINUTES * 2),
        "type": "refresh",
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_token(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        return payload
    except Exception:
        return None


def get_current_user(
        token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
) -> UserORM:
    """
    使用 OAuth2PasswordBearer 获取当前用户（必须认证）
    如果未认证或认证失败，会抛出 401 异常
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无效的认证凭据",
        headers={"WWW-Authenticate": "Bearer"},
    )

    payload = decode_token(token)
    if not payload:
        raise credentials_exception

    sub = payload.get("sub")
    if not sub:
        raise credentials_exception

    user = db.execute(select(UserORM).where(UserORM.id == int(sub))).scalar()
    if not user:
        raise credentials_exception

    return user


def get_current_active_user(
        current_user: UserORM = Depends(get_current_user),
) -> UserORM:
    """
    获取当前活跃用户（必须认证且账号已启用）
    """
    if not current_user.enable:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="用户账号已被禁用"
        )
    return current_user
