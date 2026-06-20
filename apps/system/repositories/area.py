from sqlalchemy.orm import Session

from apps.system.models import Area
from .base import BaseRepository


class AreaRepository(BaseRepository):
    _orm = Area

    @classmethod
    def get_province(cls, db: Session):
        sql = "select distinct p_code, p_name from cms_areas order by p_code"
        return cls.exec_text_sql(db, sql).all()

    @classmethod
    def get_city(cls, db: Session, province_name: str):
        sql = (
            "select distinct c_code,c_name from cms_areas "
            "where p_name = :province_name order by c_code"
        )
        return cls.exec_text_sql(
            db, sql, {"province_name": province_name}
        ).all()

    @classmethod
    def get_area(cls, db: Session, city_name: str):
        sql = (
            "select distinct cu_code,cu_name from cms_areas "
            "where c_name=:city_name order by cu_code"
        )
        return cls.exec_text_sql(db, sql, {"city_name": city_name}).all()
