from typing import Optional

from pydantic import BaseModel, conint, constr


class DepartmentCreate(BaseModel):
    name: constr(min_length=1, max_length=50)
    leader: Optional[constr(max_length=50)] = None
    enable: Optional[bool] = True
    sort: Optional[conint(ge=0)] = 0
    pid: Optional[conint(ge=0)] = 0


class DepartmentUpdate(BaseModel):
    id: int
    name: Optional[constr(min_length=1, max_length=50)] = None
    leader: Optional[constr(max_length=50)] = None
    enable: Optional[bool] = None
    sort: Optional[conint(ge=0)] = None
    pid: Optional[conint(ge=0)] = None
