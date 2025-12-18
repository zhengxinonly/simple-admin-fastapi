from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from passlib.context import CryptContext
from apps.system.crud import UserCrud
from apps.system.model import UserCreate, UserUpdate
from apps.system.orms import UserORM
from typing import Optional, List


class UserService:
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    @classmethod
    def _hash_password(cls, password: str) -> str:
        """密码加密"""
        return cls.pwd_context.hash(password)

    @classmethod
    def _verify_password(cls, plain_password: str, hashed_password: str) -> bool:
        """验证密码"""
        return cls.pwd_context.verify(plain_password, hashed_password)

    @classmethod
    def get_user_list(
        cls,
        db: Session,
        page: int = 1,
        size: int = 10,
        phone: str = None,
        school_id: str = None,
        username: str = None,
    ):
        """获取用户列表"""
        # 将参数映射到 UserCrud.search_where 的参数
        keywords = phone or username  # 使用 phone 或 username 作为关键词搜索
        conditions = UserCrud.search_where(keywords=keywords)
        return UserCrud.paginate(db, where=conditions, page=page, per_page=size)

    @classmethod
    def get_user_by_id(cls, db: Session, user_id: int) -> Optional[UserORM]:
        """根据ID获取用户"""
        return UserCrud.get_by_id(db, user_id)

    @classmethod
    def get_user_by_mobile(cls, db: Session, mobile: str) -> Optional[UserORM]:
        """根据手机号获取用户"""
        return UserCrud.find_by_mobile(db, mobile)

    @classmethod
    def create_user(cls, db: Session, user_data: UserCreate) -> UserORM:
        """创建用户"""
        # 检查手机号是否已存在
        if cls.get_user_by_mobile(db, user_data.phone):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="手机号已存在"
            )

        # 检查用户名是否已存在
        existing_user = UserCrud.get_by_field(db, "username", user_data.username)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="用户名已存在"
            )

        # 准备创建数据
        create_data = user_data.dict()
        if create_data.get("password"):
            create_data["password"] = cls._hash_password(create_data["password"])

        try:
            return UserCrud.create(db, create_data)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"创建用户失败: {str(e)}",
            )

    @classmethod
    def update_user(cls, db: Session, user_id: int, user_data: UserUpdate) -> UserORM:
        """更新用户"""
        # 检查用户是否存在
        existing_user = cls.get_user_by_id(db, user_id)

        # 准备更新数据
        update_data = user_data.dict(exclude_unset=True)

        # 如果更新密码，需要加密
        if update_data.get("password"):
            update_data["password"] = cls._hash_password(update_data["password"])

        # 如果更新手机号，检查是否重复
        if update_data.get("phone") and update_data["phone"] != existing_user.phone:
            if cls.get_user_by_mobile(db, update_data["phone"]):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST, detail="手机号已存在"
                )

        # 如果更新用户名，检查是否重复
        if (
            update_data.get("username")
            and update_data["username"] != existing_user.username
        ):
            existing_username = UserCrud.get_by_field(
                db, "username", update_data["username"]
            )
            if existing_username:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST, detail="用户名已存在"
                )

        try:
            updated_user = UserCrud.update(db, user_id, update_data)
            if not updated_user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在"
                )
            return updated_user
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"更新用户失败: {str(e)}",
            )

    @classmethod
    def delete_user(cls, db: Session, user_id: int) -> bool:
        """删除用户"""
        # 检查用户是否存在
        cls.get_user_by_id(db, user_id)

        try:
            result = UserCrud.delete(db, user_id)
            if not result:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在"
                )
            return result
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"删除用户失败: {str(e)}",
            )

    @classmethod
    def batch_delete_users(cls, db: Session, user_ids: List[int]) -> dict:
        """批量删除用户"""
        if not user_ids:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="请提供要删除的用户ID列表",
            )

        try:
            result = UserCrud.batch_delete(db, user_ids)
            return result
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"批量删除用户失败: {str(e)}",
            )

    @classmethod
    def authenticate_user(
        cls, db: Session, username: str, password: str
    ) -> Optional[UserORM]:
        """用户认证"""
        user = UserCrud.get_by_field(db, "username", username)
        if not user:
            return None

        if not cls._verify_password(password, user.password):
            return None

        return user

    @classmethod
    def change_password(
        cls, db: Session, user_id: int, old_password: str, new_password: str
    ) -> bool:
        """修改密码"""
        user = cls.get_user_by_id(db, user_id)

        # 验证旧密码
        if not cls._verify_password(old_password, user.password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="原密码错误"
            )

        # 更新密码
        hashed_password = cls._hash_password(new_password)
        try:
            UserCrud.update(db, user_id, {"password": hashed_password})
            return True
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"修改密码失败: {str(e)}",
            )

    @classmethod
    def reset_password(cls, db: Session, user_id: int, new_password: str) -> bool:
        """重置密码（管理员操作）"""
        user = cls.get_user_by_id(db, user_id)

        hashed_password = cls._hash_password(new_password)
        try:
            UserCrud.update(db, user_id, {"password": hashed_password})
            return True
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"重置密码失败: {str(e)}",
            )
