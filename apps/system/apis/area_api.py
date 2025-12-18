from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from apps.core.utils.responses import JsonResponse
from apps.core.extensions.db import get_db
from apps.system.crud import AreaCrud

router = APIRouter(prefix="/api/v1", tags=["area"])


@router.get("/area/province")
def get_province(db: Session = Depends(get_db)):
    data = AreaCrud.get_province(db)
    return JsonResponse().set_body(data).ok()


@router.get("/area/city")
def get_city(province: str = Query(...), db: Session = Depends(get_db)):
    data = AreaCrud.get_city(db, province)
    return JsonResponse().set_body(data).ok()


@router.get("/area/area")
def get_area(city: str = Query(...), db: Session = Depends(get_db)):
    data = AreaCrud.get_area(db, city)
    return JsonResponse().set_body(data).ok()
