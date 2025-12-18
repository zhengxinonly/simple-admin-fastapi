from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from apps.system.crud.role_crud import RoleCrud
from apps.system.model import RoleCreate, RoleUpdate
from apps.system.orms import RoleORM
from typing import Optional, List


class RoleService:
    @classmethod
    def get_role_list(
        cls,
        db: Session,
        page: int = 1,
        size: int = 10,
        name: str = None,
        code: str = None,
    ):
        """获取角色列表"""
        conditions = RoleCrud.search_where(name=name, code=code)
        return RoleCrud.paginate(db, where=conditions, page=page, per_page=size)

    @classmethod
    def get_role_by_id(cls, db: Session, role_id: int) -> Optional[RoleORM]:
        """根据ID获取角色"""
        role = RoleCrud.get_by_id(db, role_id)
        if not role:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="角色不存在"
            )
        return role

    @classmethod
    def get_role_by_code(cls, db: Session, code: str) -> Optional[RoleORM]:
        """根据角色编码获取角色"""
        return RoleCrud.get_by_field(db, "code", code)

    @classmethod
    def create_role(cls, db: Session, role_data: RoleCreate) -> RoleORM:
        """创建角色"""
        # 检查角色编码是否已存在
        existing_role = cls.get_role_by_code(db, role_data.code)
        if existing_role:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="角色编码已存在"
            )

        # 检查角色名称是否已存在
        existing_name = RoleCrud.get_by_field(db, "name", role_data.name)
        if existing_name:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="角色名称已存在"
            )

        try:
            return RoleCrud.create(db, role_data.dict())
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"创建角色失败: {str(e)}",
            )

    @classmethod
    def update_role(cls, db: Session, role_id: int, role_data: RoleUpdate) -> RoleORM:
        """更新角色"""
        # 检查角色是否存在
        existing_role = cls.get_role_by_id(db, role_id)

        # 准备更新数据
        update_data = role_data.dict(exclude_unset=True)

        # 如果更新角色编码，检查是否重复
        if update_data.get("code") and update_data["code"] != existing_role.code:
            if cls.get_role_by_code(db, update_data["code"]):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST, detail="角色编码已存在"
                )

        # 如果更新角色名称，检查是否重复
        if update_data.get("name") and update_data["name"] != existing_role.name:
            existing_name = RoleCrud.get_by_field(db, "name", update_data["name"])
            if existing_name:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST, detail="角色名称已存在"
                )

        try:
            updated_role = RoleCrud.update(db, role_id, update_data)
            if not updated_role:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="角色不存在"
                )
            return updated_role
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"更新角色失败: {str(e)}",
            )

    @classmethod
    def delete_role(cls, db: Session, role_id: int) -> bool:
        """删除角色"""
        # 检查角色是否存在
        cls.get_role_by_id(db, role_id)

        # 检查是否有用户关联此角色
        if RoleCrud.has_users(db, role_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="该角色下还有用户，无法删除",
            )

        try:
            result = RoleCrud.delete(db, role_id)
            if not result:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="角色不存在"
                )
            return result
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"删除角色失败: {str(e)}",
            )

    @classmethod
    def batch_delete_roles(cls, db: Session, role_ids: List[int]) -> dict:
        """批量删除角色"""
        if not role_ids:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="请提供要删除的角色ID列表",
            )

        # 检查是否有角色关联用户
        for role_id in role_ids:
            if RoleCrud.has_users(db, role_id):
                role = cls.get_role_by_id(db, role_id)
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"角色 '{role.name}' 下还有用户，无法删除",
                )

        try:
            result = RoleCrud.batch_delete(db, role_ids)
            return result
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"批量删除角色失败: {str(e)}",
            )

    @classmethod
    def get_all_roles(cls, db: Session) -> List[RoleORM]:
        """获取所有角色（用于下拉选择等）"""
        try:
            return RoleCrud.get_all(db)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"获取角色列表失败: {str(e)}",
            )

    @classmethod
    def assign_permissions(
        cls, db: Session, role_id: int, permission_ids: List[int]
    ) -> bool:
        """为角色分配权限"""
        # 检查角色是否存在
        cls.get_role_by_id(db, role_id)

        try:
            return RoleCrud.assign_permissions(db, role_id, permission_ids)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"分配权限失败: {str(e)}",
            )

    @classmethod
    def get_role_permissions(cls, db: Session, role_id: int) -> List[int]:
        """获取角色的权限ID列表"""
        # 检查角色是否存在
        cls.get_role_by_id(db, role_id)

        try:
            return RoleCrud.get_permission_ids(db, role_id)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"获取角色权限失败: {str(e)}",
            )

    @classmethod
    def toggle_status(cls, db: Session, role_id: int) -> RoleORM:
        """切换角色状态"""
        role = cls.get_role_by_id(db, role_id)

        new_status = 0 if role.status == 1 else 1

        try:
            updated_role = RoleCrud.update(db, role_id, {"status": new_status})
            return updated_role
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"切换角色状态失败: {str(e)}",
            )
