from typing import Optional

from pydantic import BaseModel, conint, constr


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
