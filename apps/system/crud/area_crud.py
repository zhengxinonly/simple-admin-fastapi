from sqlalchemy import text
from sqlalchemy.orm import Session

from apps.system.orms import AreaORM
from .base import BaseCrud


class AreaCrud(BaseCrud):
    _orm = AreaORM

    @staticmethod
    def get_province(db: Session):
        sql = "select distinct p_code, p_name from cms_area order by p_code"
        r = db.execute(text(sql))
        return r.all()

    @staticmethod
    def get_city(db: Session, province_name: str):
        sql = (
            "select distinct c_code,c_name from cms_area "
            "where p_name = :province_name order by c_code"
        )
        r = db.execute(text(sql), {"province_name": province_name})
        return r.all()

    @staticmethod
    def get_area(db: Session, city_name: str):
        sql = (
            "select distinct cu_code,cu_name from cms_area "
            "where c_name=:city_name order by cu_code"
        )
        r = db.execute(text(sql), {"city_name": city_name})
        return r.all()
