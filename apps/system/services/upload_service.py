import hashlib
from pathlib import Path

from apps.core.config import get_settings
from apps.core.exceptions import bad_request, not_found
from apps.system.schemas import UploadOrderImageResponse


class UploadService:
    upload_dir = Path("static/upload/order_ims")

    @classmethod
    def save_order_image(cls, filename: str | None, content: bytes) -> UploadOrderImageResponse:
        if not content:
            raise bad_request("上传文件不能为空")

        safe_filename = filename or "upload.bin"
        hex_name = hashlib.md5(content).hexdigest()
        ext = safe_filename.split(".")[-1] if "." in safe_filename else "bin"
        hex_filename = f"{hex_name}.{ext}"
        cls.upload_dir.mkdir(parents=True, exist_ok=True)
        file_path = cls.upload_dir / hex_filename
        file_path.write_bytes(content)
        return UploadOrderImageResponse(
            name=safe_filename,
            url=get_settings().OSS_URL + str(file_path).replace("\\", "/"),
        )

    @classmethod
    def delete_uploaded_file(cls, url: str) -> None:
        normalized_url = url.strip()
        if not normalized_url:
            raise bad_request("待删除文件地址不能为空")

        oss_url = get_settings().OSS_URL.rstrip("/")
        relative_path = (
            normalized_url[len(oss_url) :].lstrip("/")
            if oss_url and normalized_url.startswith(oss_url)
            else normalized_url.lstrip("/")
        )
        if not relative_path:
            raise bad_request("待删除文件地址无效")

        file_path = Path(relative_path)
        upload_root = cls.upload_dir.resolve()
        resolved_file = file_path.resolve()
        try:
            resolved_file.relative_to(upload_root)
        except ValueError as exc:
            raise bad_request("仅允许删除上传目录中的文件") from exc

        if not resolved_file.exists():
            raise not_found("文件不存在")

        resolved_file.unlink()
