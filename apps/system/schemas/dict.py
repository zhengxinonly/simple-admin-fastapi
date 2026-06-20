from typing import Optional

from pydantic import BaseModel, conint, constr


class DictOption(BaseModel):
    label: str
    value: str


class DictResponse(BaseModel):
    id: int
    dict_code: str
    dict_sort: Optional[int] = None
    dict_label: str
    dict_value: str
    dict_type: Optional[str] = None
    describe: Optional[str] = None
    is_default: bool
    create_at: Optional[str] = None


class DictCreate(BaseModel):
    dict_code: constr(min_length=1, max_length=50)
    dict_label: constr(min_length=1, max_length=50)
    dict_value: constr(min_length=1, max_length=50)
    dict_type: Optional[constr(max_length=50)] = None
    describe: Optional[str] = None
    dict_sort: Optional[conint(ge=0)] = 0
    is_default: Optional[bool] = False


class DictUpdate(BaseModel):
    id: int
    dict_code: Optional[constr(min_length=1, max_length=50)] = None
    dict_label: Optional[constr(min_length=1, max_length=50)] = None
    dict_value: Optional[constr(min_length=1, max_length=50)] = None
    dict_type: Optional[constr(max_length=50)] = None
    describe: Optional[str] = None
    dict_sort: Optional[conint(ge=0)] = None
    is_default: Optional[bool] = None
