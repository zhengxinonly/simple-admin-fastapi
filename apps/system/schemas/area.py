from pydantic import BaseModel


class AreaOption(BaseModel):
    code: str
    name: str
