from sqlalchemy.orm import Session
from sqlalchemy import select, func
from typing import List, Optional, Dict, Any
from apps.system.orms import RightsORM
from .base import BaseCrud


class PermissionCrud(BaseCrud):
    """权限仓库"""

    _orm = RightsORM

    @classmethod
    def create(cls, db: Session, data: dict) -> RightsORM:
        """创建权限"""
        try:
            # 处理默认值
            if not data.get("pid"):
                data["pid"] = 0
            if "sort" in data and not data["sort"]:
                data["sort"] = 0

            # 移除不需要的字段
            data.pop("create_at", None)
            data.pop("id", None)

            permission = cls._orm(**data)
            db.add(permission)
            db.commit()
            db.refresh(permission)
            return permission
        except Exception as e:
            db.rollback()
            raise e

    @classmethod
    def update(cls, db: Session, permission_id: int, data: dict) -> Optional[RightsORM]:
        """更新权限"""
        try:
            permission = cls.get_by_id(db, permission_id)
            if not permission:
                return None

            # 过滤不可更新的字段
            filtered_data = cls.filter_update_fields(data)

            # 更新字段
            for key, value in filtered_data.items():
                if hasattr(permission, key):
                    setattr(permission, key, value)

            db.commit()
            db.refresh(permission)
            return permission
        except Exception as e:
            db.rollback()
            raise e

    @classmethod
    def delete(cls, db: Session, permission_id: int) -> bool:
        """删除权限"""
        try:
            permission = cls.get_by_id(db, permission_id)
            if not permission:
                return False

            db.delete(permission)
            db.commit()
            return True
        except Exception as e:
            db.rollback()
            raise e

    @classmethod
    def batch_delete(cls, db: Session, permission_ids: List[int]) -> dict:
        """批量删除权限"""
        try:
            # 查询存在的权限
            existing_permissions = (
                db.execute(select(cls._orm).where(cls._orm.id.in_(permission_ids)))
                .scalars()
                .all()
            )

            deleted_count = len(existing_permissions)

            # 删除权限
            for permission in existing_permissions:
                db.delete(permission)

            db.commit()

            return {"deleted": deleted_count, "requested": len(permission_ids)}
        except Exception as e:
            db.rollback()
            raise e

    @classmethod
    def get_by_code(cls, db: Session, code: str) -> Optional[RightsORM]:
        """根据权限编码获取权限"""
        return db.execute(select(cls._orm).where(cls._orm.code == code)).scalar()

    @classmethod
    def get_by_field(cls, db: Session, field: str, value) -> Optional[RightsORM]:
        """根据字段获取权限"""
        if not hasattr(RightsORM, field):
            return None
        q = select(cls._orm).where(getattr(cls._orm, field) == value)
        return db.execute(q).scalar_one_or_none()

    @classmethod
    def get_by_type(cls, db: Session, permission_type: str) -> List[RightsORM]:
        """根据类型获取权限列表"""
        return (
            db.execute(select(cls._orm).where(cls._orm.type == permission_type))
            .scalars()
            .all()
        )

    @classmethod
    def get_tree_structure(cls, db: Session) -> List[Dict[str, Any]]:
        """获取权限树结构"""
        # 获取所有权限
        permissions = db.execute(select(cls._orm)).scalars().all()

        # 构建树结构
        permission_dict = {p.id: p.as_json() for p in permissions}
        tree = []

        for permission in permissions:
            perm_data = permission_dict[permission.id]
            perm_data["children"] = []

            if permission.pid == 0:
                tree.append(perm_data)
            else:
                parent = permission_dict.get(permission.pid)
                if parent:
                    if "children" not in parent:
                        parent["children"] = []
                    parent["children"].append(perm_data)

        # 排序
        def sort_tree(nodes):
            nodes.sort(key=lambda x: x.get("sort", 0))
            for node in nodes:
                if node.get("children"):
                    sort_tree(node["children"])

        sort_tree(tree)
        return tree

    @classmethod
    def get_menu_tree(cls, db: Session) -> List[Dict[str, Any]]:
        """获取菜单权限树（用于前端菜单渲染）"""
        # 获取菜单类型的权限
        menu_permissions = (
            db.execute(select(cls._orm).where(cls._orm.type.in_(["menu", "path"])))
            .scalars()
            .all()
        )

        # 构建菜单树
        menu_dict = {}
        for perm in menu_permissions:
            menu_data = {
                "id": perm.id,
                "name": perm.name,
                "code": perm.code,
                "url": perm.url,
                "icon": perm.icon_sign,
                "type": perm.type,
                "sort": perm.sort,
                "children": [],
            }
            menu_dict[perm.id] = menu_data

        tree = []
        for perm in menu_permissions:
            menu_data = menu_dict[perm.id]
            if perm.pid == 0:
                tree.append(menu_data)
            else:
                parent = menu_dict.get(perm.pid)
                if parent:
                    parent["children"].append(menu_data)

        # 排序
        def sort_menu_tree(nodes):
            nodes.sort(key=lambda x: x.get("sort", 0))
            for node in nodes:
                if node.get("children"):
                    sort_menu_tree(node["children"])

        sort_menu_tree(tree)
        return tree

    @classmethod
    def has_children(cls, db: Session, permission_id: int) -> bool:
        """检查权限是否有子权限"""
        count = db.execute(
            select(func.count(cls._orm.id)).where(cls._orm.pid == permission_id)
        ).scalar()
        return count > 0

    @classmethod
    def has_roles(cls, db: Session, permission_id: int) -> bool:
        """检查权限是否被角色使用"""
        # 这里需要根据实际的角色权限关联表来实现
        # 暂时返回False，实际使用时需要根据具体的关联表结构来实现
        from backend.apps.system.orms import RoleORM

        # 检查是否有角色关联此权限
        roles_with_permission = (
            db.execute(
                select(RoleORM)
                .join(RoleORM.rights_list)
                .where(RightsORM.id == permission_id)
            )
            .scalars()
            .all()
        )

        return len(roles_with_permission) > 0

    @classmethod
    def get_user_permissions(cls, db: Session, user_id: int) -> List[RightsORM]:
        """获取用户的所有权限"""
        from backend.apps.system.orms import UserORM

        user = db.execute(select(UserORM).where(UserORM.id == user_id)).scalar()
        if not user:
            return []

        permissions = []
        for role in user.role_list:
            permissions.extend(role.rights_list)

        # 去重
        unique_permissions = {}
        for perm in permissions:
            unique_permissions[perm.id] = perm

        return list(unique_permissions.values())

    @classmethod
    def check_user_permission(
        cls, db: Session, user_id: int, permission_code: str
    ) -> bool:
        """检查用户是否有指定权限"""
        user_permissions = cls.get_user_permissions(db, user_id)
        return any(perm.code == permission_code for perm in user_permissions)

    @classmethod
    def get_all(cls, db: Session) -> List[RightsORM]:
        """获取所有权限"""
        return db.execute(select(cls._orm)).scalars().all()

    @classmethod
    def search_where(
        cls, name: str = None, code: str = None, permission_type: str = None
    ):
        """构建搜索条件"""
        conditions = []

        if name:
            conditions.append(cls._orm.name.like(f"%{name}%"))
        if code:
            conditions.append(cls._orm.code.like(f"%{code}%"))
        if permission_type:
            conditions.append(cls._orm.type == permission_type)

        return conditions

    @classmethod
    def filter_update_fields(cls, data: dict) -> dict:
        """过滤更新字段"""
        # 移除不可更新的字段
        filtered_data = data.copy()
        filtered_data.pop("id", None)
        filtered_data.pop("create_at", None)
        return filtered_data
