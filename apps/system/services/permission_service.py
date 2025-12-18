from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from apps.system.crud.permission_crud import PermissionCrud
from apps.system.model.permission import PermissionCreate, PermissionUpdate
from apps.system.orms import RightsORM
from typing import Optional, List, Dict, Any


class PermissionService:
    
    @staticmethod
    def get_permission_list(
        cls,
        db: Session,
        page: int = 1,
        size: int = 10,
        name: str = None,
        code: str = None,
        permission_type: str = None,
    ):
        """获取权限列表"""
        conditions = PermissionCrud.search_where(
            name=name, code=code, permission_type=permission_type
        )
        return PermissionCrud.paginate(db, where=conditions, page=page, per_page=size)

    @staticmethod
    def get_permission_by_id(
        cls, db: Session, permission_id: int
    ) -> Optional[RightsORM]:
        """根据ID获取权限"""
        permission = PermissionCrud.get_by_id(db, permission_id)
        if not permission:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="权限不存在"
            )
        return permission

    @staticmethod
    def get_permission_by_code(cls, db: Session, code: str) -> Optional[RightsORM]:
        """根据权限编码获取权限"""
        return PermissionCrud.get_by_field(db, "code", code)

    @staticmethod
    def create_permission(
        cls, db: Session, permission_data: PermissionCreate
    ) -> RightsORM:
        """创建权限"""
        # 检查权限编码是否已存在
        existing_permission = cls.get_permission_by_code(db, permission_data.code)
        if existing_permission:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="权限编码已存在"
            )

        # 检查权限名称是否已存在
        existing_name = PermissionCrud.get_by_field(db, "name", permission_data.name)
        if existing_name:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="权限名称已存在"
            )

        # 如果指定了父权限，检查父权限是否存在
        if permission_data.parent_id:
            parent_permission = PermissionCrud.get_by_id(db, permission_data.parent_id)
            if not parent_permission:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST, detail="父权限不存在"
                )

        try:
            return PermissionCrud.create(db, permission_data.dict())
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"创建权限失败: {str(e)}",
            )

    @staticmethod
    def update_permission(
        cls, db: Session, permission_id: int, permission_data: PermissionUpdate
    ) -> RightsORM:
        """更新权限"""
        # 检查权限是否存在
        existing_permission = cls.get_permission_by_id(db, permission_id)

        # 准备更新数据
        update_data = permission_data.dict(exclude_unset=True)

        # 如果更新权限编码，检查是否重复
        if update_data.get("code") and update_data["code"] != existing_permission.code:
            if cls.get_permission_by_code(db, update_data["code"]):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST, detail="权限编码已存在"
                )

        # 如果更新权限名称，检查是否重复
        if update_data.get("name") and update_data["name"] != existing_permission.name:
            existing_name = PermissionCrud.get_by_field(db, "name", update_data["name"])
            if existing_name:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST, detail="权限名称已存在"
                )

        # 如果更新父权限，检查父权限是否存在且不能是自己
        if "parent_id" in update_data:
            if update_data["parent_id"]:
                if update_data["parent_id"] == permission_id:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="不能将自己设置为父权限",
                    )
                parent_permission = PermissionCrud.get_by_id(
                    db, update_data["parent_id"]
                )
                if not parent_permission:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST, detail="父权限不存在"
                    )

        try:
            updated_permission = PermissionCrud.update(db, permission_id, update_data)
            if not updated_permission:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="权限不存在"
                )
            return updated_permission
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"更新权限失败: {str(e)}",
            )

    @staticmethod
    def delete_permission(cls, db: Session, permission_id: int) -> bool:
        """删除权限"""
        # 检查权限是否存在
        cls.get_permission_by_id(db, permission_id)

        # 检查是否有子权限
        if PermissionCrud.has_children(db, permission_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="该权限下还有子权限，无法删除",
            )

        # 检查是否有角色关联此权限
        if PermissionCrud.has_roles(db, permission_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="该权限已被角色使用，无法删除",
            )

        try:
            result = PermissionCrud.delete(db, permission_id)
            if not result:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="权限不存在"
                )
            return result
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"删除权限失败: {str(e)}",
            )

    @staticmethod
    def batch_delete_permissions(cls, db: Session, permission_ids: List[int]) -> dict:
        """批量删除权限"""
        if not permission_ids:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="请提供要删除的权限ID列表",
            )

        # 检查是否有权限有子权限或被角色使用
        for permission_id in permission_ids:
            if PermissionCrud.has_children(db, permission_id):
                permission = cls.get_permission_by_id(db, permission_id)
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"权限 '{permission.name}' 下还有子权限，无法删除",
                )

            if PermissionCrud.has_roles(db, permission_id):
                permission = cls.get_permission_by_id(db, permission_id)
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"权限 '{permission.name}' 已被角色使用，无法删除",
                )

        try:
            result = PermissionCrud.batch_delete(db, permission_ids)
            return result
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"批量删除权限失败: {str(e)}",
            )

    @staticmethod
    def get_permission_tree(cls, db: Session) -> List[Dict[str, Any]]:
        """获取权限树结构"""
        try:
            return PermissionCrud.get_tree_structure(db)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"获取权限树失败: {str(e)}",
            )

    @staticmethod
    def get_all_permissions(cls, db: Session) -> List[RightsORM]:
        """获取所有权限（用于下拉选择等）"""
        try:
            return PermissionCrud.get_all(db)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"获取权限列表失败: {str(e)}",
            )

    @staticmethod
    def get_permissions_by_type(
        cls, db: Session, permission_type: str
    ) -> List[RightsORM]:
        """根据类型获取权限"""
        try:
            return PermissionCrud.get_by_type(db, permission_type)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"获取权限列表失败: {str(e)}",
            )

    @staticmethod
    def get_menu_permissions(cls, db: Session) -> List[Dict[str, Any]]:
        """获取菜单权限树（用于前端菜单渲染）"""
        try:
            return PermissionCrud.get_menu_tree(db)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"获取菜单权限失败: {str(e)}",
            )

    @staticmethod
    def get_user_permissions(cls, db: Session, user_id: int) -> List[RightsORM]:
        """获取用户的所有权限（通过角色）"""
        try:
            return PermissionCrud.get_user_permissions(db, user_id)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"获取用户权限失败: {str(e)}",
            )

    @staticmethod
    def check_user_permission(
        cls, db: Session, user_id: int, permission_code: str
    ) -> bool:
        """检查用户是否有指定权限"""
        try:
            return PermissionCrud.check_user_permission(db, user_id, permission_code)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"检查用户权限失败: {str(e)}",
            )

    @staticmethod
    def toggle_status(cls, db: Session, permission_id: int) -> RightsORM:
        """切换权限状态"""
        permission = cls.get_permission_by_id(db, permission_id)

        new_status = 0 if permission.status == 1 else 1

        try:
            updated_permission = PermissionCrud.update(
                db, permission_id, {"status": new_status}
            )
            return updated_permission
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"切换权限状态失败: {str(e)}",
            )
