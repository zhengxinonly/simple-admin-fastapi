from sqlalchemy.orm import Session

from apps.core.exceptions import bad_request
from apps.system.repositories import AreaRepository
from apps.system.schemas import AreaOption


class AreaService:
    @staticmethod
    def _validate_keyword(value: str, field_name: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise bad_request(f"{field_name}不能为空")
        return normalized

    @staticmethod
    def _build_options(rows) -> list[AreaOption]:
        return [AreaOption(code=item[0], name=item[1]) for item in rows]

    @staticmethod
    def get_provinces(db: Session) -> list[AreaOption]:
        return AreaService._build_options(AreaRepository.get_province(db))

    @staticmethod
    def get_cities(db: Session, province: str) -> list[AreaOption]:
        province_name = AreaService._validate_keyword(province, "省份名称")
        return AreaService._build_options(AreaRepository.get_city(db, province_name))

    @staticmethod
    def get_areas(db: Session, city: str) -> list[AreaOption]:
        city_name = AreaService._validate_keyword(city, "城市名称")
        return AreaService._build_options(AreaRepository.get_area(db, city_name))
