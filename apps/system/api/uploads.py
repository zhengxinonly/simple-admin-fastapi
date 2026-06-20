from fastapi import APIRouter, File, UploadFile, status

from apps.core.response_models import ApiResponseModel
from apps.core.utils.response_code import ResponseCodeEnum
from apps.core.utils.responses import JsonResponse
from apps.system.schemas import DeleteUploadRequest, UploadOrderImageResponse
from apps.system.services.upload_service import UploadService

router = APIRouter(prefix="/api/v1", tags=["uploads"])


@router.post(
    "/upload/order_img",
    response_model=ApiResponseModel[UploadOrderImageResponse],
    status_code=status.HTTP_200_OK,
    summary="上传订单图片",
    description="上传订单相关图片，并返回文件名称和可访问 URL。",
)
async def upload_order_img(file: UploadFile = File(...)):
    content = await file.read()
    data = UploadService.save_order_image(file.filename, content)
    return (
        JsonResponse()
        .set_body(data)
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.put(
    "/upload/order_img",
    response_model=ApiResponseModel[None],
    status_code=status.HTTP_200_OK,
    summary="删除订单图片",
    description="按图片 URL 删除已上传的订单图片文件。",
)
async def put_order_img(data: DeleteUploadRequest):
    UploadService.delete_uploaded_file(data.url)
    return (
        JsonResponse()
        .set_msg("删除图片成功")
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )
