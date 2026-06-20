from datetime import datetime, timedelta, timezone
from typing import Any, Optional

import jwt
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.orm import Session

from apps.core.config import get_settings, Settings
from apps.core.database import get_db
from apps.core.exceptions import forbidden, unauthorized
from apps.system.models import User

settings: Settings = get_settings()
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")

# OAuth2 配置
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/oauth-login")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def credentials_exception(detail: str = "无效的认证凭据"):
    return unauthorized(
        detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


def inactive_user_exception():
    return forbidden("用户账号已被禁用")


def create_access_token(user: User) -> str:
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {
        "sub": str(user.id),
        "iat": int(now.timestamp()),
        "exp": int(expires_at.timestamp()),
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def create_refresh_token(user: User) -> str:
    now = datetime.now(timezone.utc)
    expires_at = now + settings.JWT_ACCESS_TOKEN_EXPIRES
    payload = {
        "sub": str(user.id),
        "iat": int(now.timestamp()),
        "exp": int(expires_at.timestamp()),
        "type": "refresh",
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_token(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        return payload
    except Exception:
        return None


def require_token_payload(token: str, detail: str = "无效的认证凭据") -> dict[str, Any]:
    payload = decode_token(token)
    if not payload:
        raise credentials_exception(detail)
    return payload


def get_user_by_subject(
    db: Session,
    subject: str | int | None,
    detail: str = "无效的认证凭据",
) -> User:
    if subject is None:
        raise credentials_exception(detail)

    user = db.execute(select(User).where(User.id == int(subject))).scalar()
    if not user:
        raise credentials_exception(detail)
    return user


def get_user_by_token(
    db: Session,
    token: str,
    detail: str = "无效的认证凭据",
) -> User:
    payload = require_token_payload(token, detail=detail)
    return get_user_by_subject(db, payload.get("sub"), detail=detail)


def get_current_user(
        token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
) -> User:
    """
    使用 OAuth2PasswordBearer 获取当前用户（必须认证）
    如果未认证或认证失败，会抛出 401 异常
    """
    return get_user_by_token(db, token)


def get_current_active_user(
        current_user: User = Depends(get_current_user),
) -> User:
    """
    获取当前活跃用户（必须认证且账号已启用）
    """
    if not current_user.enable:
        raise inactive_user_exception()
    return current_user
