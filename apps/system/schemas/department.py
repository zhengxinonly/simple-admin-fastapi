from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field, conint, constr


class DepartmentTreeOption(BaseModel):
    label: str
    value: int


class DepartmentResponse(BaseModel):
    id: int
    name: str
    leader: Optional[str] = None
    enable: bool
    sort: int
    create_at: Optional[str] = None
    update_at: Optional[str] = None
    pid: int


class DepartmentTreeNode(DepartmentResponse):
    children: list["DepartmentTreeNode"] = Field(default_factory=list)
    isParent: bool = False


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
