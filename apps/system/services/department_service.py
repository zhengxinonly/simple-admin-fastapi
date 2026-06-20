from sqlalchemy.orm import Session

from apps.core.exceptions import bad_request, not_found
from apps.system.models import Department
from apps.system.repositories import DepartmentRepository
from apps.system.schemas import (
    DepartmentResponse,
    DepartmentTreeNode,
    DepartmentTreeOption,
)


class DepartmentService:
    @staticmethod
    def _format_datetime(value) -> str | None:
        return value.strftime("%Y-%m-%d %H:%M:%S") if value else None

    @classmethod
    def serialize_department(cls, item: Department) -> DepartmentResponse:
        return DepartmentResponse(
            id=item.id,
            name=item.name,
            leader=item.leader,
            enable=bool(item.enable),
            sort=item.sort or 0,
            create_at=cls._format_datetime(item.create_at),
            update_at=cls._format_datetime(item.update_at),
            pid=item.pid or 0,
        )

    @classmethod
    def serialize_department_tree(cls, item: Department) -> DepartmentTreeNode:
        children: list[DepartmentTreeNode] = []
        for child in item.children:
            if child.children:
                child_children = [
                    cls.serialize_department_tree(sub_child)
                    for sub_child in child.children
                ]
                child_children.sort(key=lambda item: item.sort)
            else:
                child_children = []

            children.append(
                DepartmentTreeNode(
                    **cls.serialize_department(child).model_dump(),
                    children=child_children,
                    isParent=bool(child_children),
                )
            )

        children.sort(key=lambda item: item.sort)
        return DepartmentTreeNode(
            **cls.serialize_department(item).model_dump(),
            children=children,
            isParent=bool(children),
        )

    @classmethod
    def list_departments(cls, db: Session, page: int, size: int):
        pages = DepartmentRepository.paginate_root(db, page=page, per_page=size)
        ret = [cls.serialize_department_tree(item) for item in pages.items]
        ret.sort(key=lambda item: item.sort)
        return pages, ret

    @staticmethod
    def get_department_tree_options(db: Session) -> list[DepartmentTreeOption]:
        roots = DepartmentRepository.list_top_level(db)
        return [
            DepartmentTreeOption(label=item.name, value=item.id)
            for item in roots
        ]

    @staticmethod
    def create_department(db: Session, data) -> Department:
        payload = data.model_dump() if hasattr(data, "model_dump") else data
        return DepartmentRepository.create(db, payload)

    @staticmethod
    def update_department(db: Session, department_id: int, data) -> Department:
        payload = (
            data.model_dump(exclude_unset=True)
            if hasattr(data, "model_dump")
            else dict(data)
        )
        payload.pop("id", None)
        payload.pop("update_at", None)
        department = DepartmentRepository.update(db, department_id, payload)
        if not department:
            raise not_found("部门不存在")
        return department

    @staticmethod
    def delete_department(db: Session, department_id: int) -> None:
        success = DepartmentRepository.delete(db, department_id)
        if not success:
            raise not_found("部门不存在")

    @staticmethod
    def batch_delete_departments(db: Session, ids: list[int]) -> dict:
        if not ids:
            raise bad_request("请提供部门 ID 列表")
        return DepartmentRepository.batch_delete(db, ids)
