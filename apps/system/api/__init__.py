"""System module API routers."""

from .areas import router as area_router
from .auth import router as auth_router
from .departments import router as department_router
from .dicts import router as dict_router
from .permissions import router as permission_router
from .roles import router as role_router
from .uploads import router as upload_router
from .users import router as user_router

all_routers = (
    auth_router,
    user_router,
    role_router,
    department_router,
    area_router,
    permission_router,
    dict_router,
    upload_router,
)

__all__ = [
    "all_routers",
    "area_router",
    "auth_router",
    "department_router",
    "dict_router",
    "permission_router",
    "role_router",
    "upload_router",
    "user_router",
]
