from typing import Optional

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from apps.core.utils.responses import JsonResponse
from apps.system.orms import DepartmentORM, UserORM
from apps.core.extensions.db import get_db
from apps.system.crud import UserCrud

router = APIRouter(prefix="/api/v1", tags=["user"])


@router.get("/user")
def get_users(
        page: int = Query(1, ge=1),
        size: int = Query(10, ge=1, le=200),
        phone: Optional[str] = Query(default=None),
        school_id: Optional[int] = Query(default=None),
        username: Optional[str] = Query(default=None),
        db: Session = Depends(get_db),
):
    """用户列表只读接口（兼容旧版参数名）。"""
    try:
        where = []
        if phone:
            # 旧版参数 phone 映射到模型字段 mobile
            where.append(UserORM.mobile.like(f"%{phone}%"))
        if school_id is not None and hasattr(UserORM, "school_id"):
            where.append(getattr(UserORM, "school_id") == school_id)
        if username:
            where.append(UserORM.username.like(f"%{username}%"))

        pages = UserCrud.paginate(
            db,
            where=where,
            order_by=UserORM.create_at.desc(),
            page=page,
            per_page=size,
        )
        items = pages.items

        ret = []
        for item in items:
            d = item.as_json()
            # 动态关系 all() 取列表
            d["role_ids"] = [r.id for r in item.role_list.all()]
            d["department_ids"] = [r.id for r in item.department_list.all()]
            ret.append(d)

        return (
            JsonResponse()
            .set_table_info(pages)
            .set_body(ret)
            .set_msg("查询用户数据成功")
            .ok()
        )
    except Exception as e:
        return JsonResponse().set_msg(f"用户查询失败: {e}").error()


@router.post("/user")
async def create_user(request: Request, db: Session = Depends(get_db)):
    try:
        data = await request.json()
        user = UserCrud.create(db, data)
        return JsonResponse().set_msg("创建用户成功").ok()
    except Exception as e:
        return JsonResponse().set_msg(f"创建用户失败: {e}").error()


@router.put("/user")
async def update_user(request: Request, db: Session = Depends(get_db)):
    try:
        data = await request.json()
        uid = data.get("id")
        if not uid:
            return JsonResponse().set_msg("缺少用户 ID").failure()

        user = UserCrud.update(db, uid, data)
        if not user:
            return JsonResponse().set_msg("用户不存在").failure()
        return JsonResponse().set_msg("修改用户信息成功").ok()
    except Exception as e:
        return JsonResponse().set_msg(f"修改用户失败: {e}").error()


@router.get("/user/tree_select")
def get_user_tree_select(
        department_id: Optional[int] = Query(default=0),
        db: Session = Depends(get_db),
):
    """出库人员下拉选项（与 Flask 版本兼容）。
    - 指定 department_id 时返回该部门人员；否则返回所有启用用户。
    - 结果结构：[{ label: username, value: id }]
    """
    if department_id:
        dept = db.execute(
            select(DepartmentORM).where(DepartmentORM.id == department_id)
        ).scalar()
        if not dept:
            return JsonResponse().set_msg("部门不存在").failure()
        data_list = dept.user_list
    else:
        data_list = db.execute(select(UserORM)).scalars().all()

    ret = []
    for data in data_list:
        # 返回全部用户，保持与旧版兼容（旧版使用 is_disable 判定）
        ret.append({"label": data.username, "value": data.id})
    return JsonResponse().set_msg("获取树状数据成功").set_body(ret).ok()


@router.get("/user/{_id}")
def get_user_detail(_id: int, db: Session = Depends(get_db)):
    user = UserCrud.get_by_id(db, _id)
    if not user:
        return JsonResponse().set_msg("用户不存在").failure()
    return JsonResponse().set_body(user.as_json()).ok()


@router.get("/user/user_role/{uid}")
@router.get("/user/user_roles/{uid}")
def get_user_role(uid: int, db: Session = Depends(get_db)):
    user = UserCrud.get_by_id(db, uid)
    if not user:
        return JsonResponse().set_msg("用户不存在").failure()
    wn_role_list = [r.id for r in user.role_list.all()]
    return JsonResponse().set_body(wn_role_list).ok()
