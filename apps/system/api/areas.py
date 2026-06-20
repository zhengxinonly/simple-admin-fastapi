from fastapi import APIRouter, Query, status

from apps.core.deps import DbSession
from apps.core.response_models import ApiResponseModel
from apps.core.utils.response_code import ResponseCodeEnum
from apps.core.utils.responses import JsonResponse
from apps.system.schemas import AreaOption
from apps.system.services.area_service import AreaService

router = APIRouter(prefix="/api/v1", tags=["areas"])


@router.get(
    "/area/province",
    response_model=ApiResponseModel[list[AreaOption]],
    status_code=status.HTTP_200_OK,
    summary="获取省份列表",
    description="返回所有可用的省份选项。",
)
def get_province(db: DbSession):
    data = AreaService.get_provinces(db)
    return (
        JsonResponse()
        .set_body(data)
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.get(
    "/area/city",
    response_model=ApiResponseModel[list[AreaOption]],
    status_code=status.HTTP_200_OK,
    summary="获取城市列表",
    description="根据省份编码或名称返回对应城市选项。",
)
def get_city(
    db: DbSession,
    province: str = Query(..., min_length=1, description="省份名称"),
):
    data = AreaService.get_cities(db, province)
    return (
        JsonResponse()
        .set_body(data)
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.get(
    "/area/area",
    response_model=ApiResponseModel[list[AreaOption]],
    status_code=status.HTTP_200_OK,
    summary="获取区县列表",
    description="根据城市编码或名称返回对应区县选项。",
)
def get_area(
    db: DbSession,
    city: str = Query(..., min_length=1, description="城市名称"),
):
    data = AreaService.get_areas(db, city)
    return (
        JsonResponse()
        .set_body(data)
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )
