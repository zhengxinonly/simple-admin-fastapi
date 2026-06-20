from sqlalchemy.orm import Session

from apps.core.exceptions import bad_request, not_found
from apps.system.models import DictEntry
from apps.system.repositories import DictRepository
from apps.system.schemas import DictOption, DictResponse


class DictService:
    @staticmethod
    def _format_datetime(value) -> str | None:
        return value.strftime("%Y-%m-%d %H:%M:%S") if value else None

    @classmethod
    def serialize_dict(cls, item: DictEntry) -> DictResponse:
        return DictResponse(
            id=item.id,
            dict_code=item.dict_code,
            dict_sort=item.dict_sort,
            dict_label=item.dict_label,
            dict_value=item.dict_value,
            dict_type=item.dict_type,
            describe=item.describe,
            is_default=bool(item.is_default),
            create_at=cls._format_datetime(item.create_at),
        )

    @classmethod
    def list_dicts(
        cls,
        db: Session,
        page: int = 1,
        size: int = 10,
        key: str | None = None,
    ) -> tuple[object, list[DictResponse]]:
        where = DictRepository.search_where(key=key)
        pages = DictRepository.paginate(db, where=where, page=page, per_page=size)
        data = [cls.serialize_dict(item) for item in pages.items]
        return pages, data

    @staticmethod
    def search_dict_options(
        db: Session, dict_code: str | None = None
    ) -> list[DictOption]:
        items = DictRepository.list_by_code(db, dict_code=dict_code)
        return [
            DictOption(label=item.dict_label, value=item.dict_value) for item in items
        ]

    @staticmethod
    def create_dict(db: Session, data) -> DictEntry:
        payload = data.model_dump() if hasattr(data, "model_dump") else dict(data)
        return DictRepository.create(db, payload)

    @staticmethod
    def update_dict(db: Session, dict_id: int, data) -> DictEntry:
        payload = (
            data.model_dump(exclude_unset=True)
            if hasattr(data, "model_dump")
            else dict(data)
        )
        payload.pop("id", None)
        dict_obj = DictRepository.update(db, dict_id, payload)
        if not dict_obj:
            raise not_found("字典不存在")
        return dict_obj

    @staticmethod
    def delete_dict(db: Session, dict_id: int) -> None:
        success = DictRepository.delete(db, dict_id)
        if not success:
            raise not_found("字典不存在")

    @staticmethod
    def batch_delete_dicts(db: Session, ids: list[int]) -> dict:
        if not ids:
            raise bad_request("请提供字典 ID 列表")
        return DictRepository.batch_delete(db, ids)
