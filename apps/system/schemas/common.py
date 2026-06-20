from typing import List
from pydantic import BaseModel, Field


class BatchDelete(BaseModel):
    ids: List[int] = Field(..., min_length=1)


class BatchDeleteResult(BaseModel):
    deleted: int = Field(..., ge=0)
    requested: int = Field(..., ge=0)
