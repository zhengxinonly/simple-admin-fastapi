from pydantic import BaseModel, Field


class UploadOrderImageResponse(BaseModel):
    name: str
    url: str


class DeleteUploadRequest(BaseModel):
    url: str = Field(..., min_length=1, description="待删除文件 URL")
