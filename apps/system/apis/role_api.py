from typing import Optional

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from apps.core.utils.responses import JsonResponse
from apps.system.orms import RoleORM
from apps.core.extensions.db import get_db
from apps.system.crud import RoleCrud


router = APIRouter(prefix="/api/v1", tags=["role"])


@router.get("/role")
def get_roles(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=200),
    name: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    try:
        where = []
        if name:
            where.append(RoleORM.name.like(f"%{name}%"))

        pages = RoleCrud.paginate(db, where=where, page=page, per_page=size)
        return JsonResponse().set_table(pages).ok()
    except Exception as e:
        return JsonResponse().set_msg(f"查询角色数据失败: {e}").error()


@router.get("/role/tree_select")
def get_role_tree_select(db: Session = Depends(get_db)):
    role_list = db.execute(select(RoleORM)).scalars().all()
    ret = [{"label": role.name, "value": role.id} for role in role_list]
    return JsonResponse().set_body(ret).ok()


@router.get("/role/{_id}")
def get_role(_id: int, db: Session = Depends(get_db)):
    role = db.execute(select(RoleORM).where(RoleORM.id == _id)).scalar()
    if not role:
        return JsonResponse().set_msg("角色不存在").failure()
    return JsonResponse().set_body(role.as_json()).ok()


@router.get("/role/role_rights/{rid}")
def role_rights(rid: int, db: Session = Depends(get_db)):
    role = db.execute(select(RoleORM).where(RoleORM.id == rid)).scalar()
    if not role:
        return JsonResponse().set_msg("角色不存在").failure()
    own_rights_list = []
    for r in role.rights_list.all():
        if r.type == "auth":
            own_rights_list.append(r.id)
        elif r.type == "path":
            # 没有子节点的路径视为权限叶子节点
            if not r.children:
                own_rights_list.append(r.id)
    return JsonResponse().set_body(own_rights_list).set_msg("返回角色权限数据成功").ok()


@router.post("/role")
async def create_role(request: Request, db: Session = Depends(get_db)):
    try:
        data = await request.json()
        role = RoleCrud.create(db, data)
        return JsonResponse().set_msg("创建角色成功").ok()
    except Exception as e:
        return JsonResponse().set_msg(f"创建角色失败: {e}").error()


@router.put("/role")
async def update_role(request: Request, db: Session = Depends(get_db)):
    try:
        data = await request.json()
        rid = data.get("id")
        if not rid:
            return JsonResponse().set_msg("缺少角色 ID").failure()
        data.pop("id", None)
        role = RoleCrud.update(db, rid, data)
        if not role:
            return JsonResponse().set_msg("角色不存在").failure()
        return JsonResponse().set_msg("修改角色信息成功").ok()
    except Exception as e:
        return JsonResponse().set_msg(f"修改角色失败: {e}").error()


@router.delete("/role/{_id}")
def delete_role(_id: int, db: Session = Depends(get_db)):
    try:
        success = RoleCrud.delete(db, _id)
        if not success:
            return JsonResponse().set_msg("角色不存在").failure()
        return JsonResponse().set_msg("删除角色成功").ok()
    except Exception as e:
        return JsonResponse().set_msg(f"删除角色失败: {e}").error()


@router.put("/role/role_rights/{rid}")
async def change_role_rights(rid: int, request: Request, db: Session = Depends(get_db)):
    try:
        body = await request.json()
        rights_ids = body.get("rights_ids", [])
        if rights_ids is None:
            rights_ids = []
        success = RoleCrud.assign_permissions(db, rid, rights_ids)
        if not success:
            return JsonResponse().set_msg("角色不存在").failure()
        return JsonResponse().set_msg("授权成功").ok()
    except Exception as e:
        return JsonResponse().set_msg(f"授权失败: {e}").error()
