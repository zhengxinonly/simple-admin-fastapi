from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from apps.core.database import get_db
from apps.core.security import get_current_active_user, get_current_user
from apps.system.models import User

DbSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]
CurrentActiveUser = Annotated[User, Depends(get_current_active_user)]
