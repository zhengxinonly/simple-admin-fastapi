import os
import hashlib

from fastapi import APIRouter, UploadFile, File

from apps.core.config import get_settings
from apps.core.utils.responses import JsonResponse

router = APIRouter(prefix="/api/v1", tags=["upload"])


@router.post("/upload/order_img")
async def upload_order_img(file: UploadFile = File(...)):
    # 1. 读取图片文件
    filename = file.filename
    content = await file.read()

    hex_name = hashlib.md5(content).hexdigest()
    ext = filename.split(".")[-1] if "." in filename else "bin"
    hex_filename = f"{hex_name}.{ext}"

    # 检查目录是否存在，不存在则创建
    upload_dir = "static/upload/order_ims/"
    os.makedirs(upload_dir, exist_ok=True)

    file_path = upload_dir + hex_filename

    with open(file_path, mode="wb") as f:
        f.write(content)

    data = {"name": filename, "url": get_settings().OSS_URL + file_path}
    return JsonResponse().set_body(data).ok()


@router.put("/upload/order_img")
async def put_order_img(data: dict):
    # 1. 读取图片文件
    file_path = str(data.get("url", "")).strip("/")
    # 暂时不删除（保持与 Flask 版本行为一致）
    if os.path.exists(file_path):
        os.remove(file_path)
    return JsonResponse().set_msg("删除图片成功").ok()
