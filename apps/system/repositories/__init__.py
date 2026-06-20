"""Data access layer for the system module."""

from .area import AreaRepository
from .base import BaseRepository
from .department import DepartmentRepository
from .dict import DictRepository
from .permission import PermissionRepository
from .role import RoleRepository
from .user import UserRepository

__all__ = [
    "AreaRepository",
    "BaseRepository",
    "DepartmentRepository",
    "DictRepository",
    "PermissionRepository",
    "RoleRepository",
    "UserRepository",
]
