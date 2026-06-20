from typing import Any, List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from apps.core.exceptions import bad_request, not_found
from apps.core.security import hash_password, verify_password
from apps.system.models import Department, User
from apps.system.repositories import UserRepository
from apps.system.schemas import UserResponse, UserTreeOption


class UserService:
    @staticmethod
    def _format_datetime(value) -> str | None:
        return value.strftime("%Y-%m-%d %H:%M:%S") if value else None

    @staticmethod
    def serialize_user(user: User) -> UserResponse:
        return UserResponse(
            id=user.id,
            username=user.username,
            mobile=user.mobile,
            email=user.email,
            avatar=user.avatar,
            enable=user.enable,
            create_at=UserService._format_datetime(user.create_at),
            role_ids=[role.id for role in user.roles],
            department_ids=[department.id for department in user.departments],
        )

    @classmethod
    def get_user_list(
        cls,
        db: Session,
        page: int = 1,
        size: int = 10,
        phone: str = None,
        username: str = None,
    ):
        """获取用户列表"""
        where = []
        if phone:
            where.append(User.mobile.like(f"%{phone}%"))
        if username:
            where.append(User.username.like(f"%{username}%"))

        return UserRepository.paginate(
            db,
            where=where,
            order_by=User.create_at.desc(),
            page=page,
            per_page=size,
        )

    @classmethod
    def get_user_by_id(cls, db: Session, user_id: int) -> Optional[User]:
        """根据ID获取用户"""
        return UserRepository.get_by_id(db, user_id)

    @classmethod
    def get_user_by_mobile(cls, db: Session, mobile: str) -> Optional[User]:
        """根据手机号获取用户"""
        return UserRepository.find_by_mobile(db, mobile)

    @classmethod
    def create_user(cls, db: Session, user_data: Any) -> User:
        """创建用户"""
        mobile = getattr(user_data, "mobile", None) or getattr(user_data, "phone", None)
        if cls.get_user_by_mobile(db, mobile):
            raise bad_request("手机号已存在")
        existing_user = UserRepository.get_by_field(db, "username", user_data.username)
        if existing_user:
            raise bad_request("用户名已存在")
        create_data = (
            user_data.model_dump() if hasattr(user_data, "model_dump") else user_data.dict()
        )
        if create_data.get("phone") and not create_data.get("mobile"):
            create_data["mobile"] = create_data["phone"]
        create_data.pop("phone", None)
        if create_data.get("password"):
            create_data["password_hash"] = hash_password(create_data.pop("password"))

        return UserRepository.create(db, create_data)

    @classmethod
    def update_user(cls, db: Session, user_id: int, user_data: Any) -> User:
        """更新用户"""
        existing_user = cls.get_user_by_id(db, user_id)
        if not existing_user:
            raise not_found("用户不存在")
        update_data = (
            user_data.model_dump(exclude_unset=True)
            if hasattr(user_data, "model_dump")
            else user_data.dict(exclude_unset=True)
        )
        if update_data.get("phone") and not update_data.get("mobile"):
            update_data["mobile"] = update_data["phone"]
        update_data.pop("phone", None)
        if update_data.get("password"):
            update_data["password_hash"] = hash_password(update_data.pop("password"))

        if update_data.get("mobile") and update_data["mobile"] != existing_user.mobile:
            if cls.get_user_by_mobile(db, update_data["mobile"]):
                raise bad_request("手机号已存在")
        if (
            update_data.get("username")
            and update_data["username"] != existing_user.username
        ):
            existing_username = UserRepository.get_by_field(
                db, "username", update_data["username"]
            )
            if existing_username:
                raise bad_request("用户名已存在")

        updated_user = UserRepository.update(db, user_id, update_data)
        if not updated_user:
            raise not_found("用户不存在")
        return updated_user

    @classmethod
    def delete_user(cls, db: Session, user_id: int) -> bool:
        """删除用户"""
        cls.get_user_by_id(db, user_id)

        result = UserRepository.delete(db, user_id)
        if not result:
            raise not_found("用户不存在")
        return result

    @classmethod
    def batch_delete_users(cls, db: Session, user_ids: List[int]) -> dict:
        """批量删除用户"""
        if not user_ids:
            raise bad_request("请提供要删除的用户ID列表")

        return UserRepository.batch_delete(db, user_ids)

    @classmethod
    def authenticate_user(
        cls, db: Session, mobile: str, password: str
    ) -> Optional[User]:
        """用户认证"""
        user = UserRepository.find_by_mobile(db, mobile)
        if not user:
            return None

        if not verify_password(password, user.password_hash):
            return None

        return user

    @classmethod
    def change_password(
        cls, db: Session, user_id: int, old_password: str, new_password: str
    ) -> bool:
        """修改密码"""
        user = cls.get_user_by_id(db, user_id)

        if not user:
            raise not_found("用户不存在")
        if not verify_password(old_password, user.password_hash):
            raise bad_request("原密码错误")

        UserRepository.update(db, user_id, {"password_hash": hash_password(new_password)})
        return True

    @classmethod
    def reset_password(cls, db: Session, user_id: int, new_password: str) -> bool:
        """重置密码（管理员操作）"""
        user = cls.get_user_by_id(db, user_id)
        if not user:
            raise not_found("用户不存在")

        UserRepository.update(db, user_id, {"password_hash": hash_password(new_password)})
        return True

    @classmethod
    def list_users(
        cls,
        db: Session,
        page: int = 1,
        size: int = 10,
        phone: str | None = None,
        username: str | None = None,
    ) -> tuple[Any, list[UserResponse]]:
        pages = cls.get_user_list(
            db, page=page, size=size, phone=phone, username=username
        )
        data = [cls.serialize_user(item) for item in pages.items]
        return pages, data

    @classmethod
    def get_user_tree_options(
        cls, db: Session, department_id: int | None = 0
    ) -> list[UserTreeOption]:
        if department_id:
            dept = db.execute(
                select(Department).where(Department.id == department_id)
            ).scalar()
            if not dept:
                raise not_found("部门不存在")
            data_list = dept.users
        else:
            data_list = db.execute(select(User)).scalars().all()

        return [UserTreeOption(label=user.username, value=user.id) for user in data_list]

    @classmethod
    def get_user_role_ids(cls, db: Session, user_id: int) -> list[int]:
        user = cls.get_user_by_id(db, user_id)
        if not user:
            raise not_found("用户不存在")
        return [role.id for role in user.roles]
