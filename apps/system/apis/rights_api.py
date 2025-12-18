from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from apps.core.utils.responses import JsonResponse
from apps.system.orms import RightsORM, UserORM
from apps.core.extensions.db import get_db
from apps.core.utils.pagination import SimplePagination
from apps.core.auth import get_current_user
from apps.system.model.permission import PermissionCreate, PermissionUpdate
from apps.system.model.common import BatchDelete
from apps.system.crud import PermissionCrud

router = APIRouter(prefix="/api/v1", tags=["rights"])


@router.get("/rights")
@router.get("/rights/treetable")
def get_list_with_treetable(
        page: int = Query(1, ge=1),
        size: Optional[int] = Query(None, ge=1, le=200),
        per_page: Optional[int] = Query(None, ge=1, le=200),
        db: Session = Depends(get_db),
):
    try:
        page_size = per_page or size or 10

        # Count top-level menus (match legacy filter: type == "menu")
        total = (
                db.execute(
                    select(func.count(RightsORM.id)).where(RightsORM.type == "menu")
                ).scalar()
                or 0
        )

        # Query menu rights with pagination
        q = select(RightsORM).where(RightsORM.type == "menu")
        items = (
            db.execute(q.offset((page - 1) * page_size).limit(page_size))
            .scalars()
            .all()
        )

        # Build tree table data
        ret = []
        for item in items:
            data = item.as_json()
            data["children"] = []
            for child in item.children:
                child_data = child.as_json()
                if child.children:
                    child_data["children"] = [
                        sub_child.as_json() for sub_child in child.children
                    ]
                    child_data["children"].sort(key=lambda x: x["sort"])
                    child_data["isParent"] = True
                data["children"].append(child_data)
                data["isParent"] = True
            data["children"].sort(key=lambda x: x["sort"])
            ret.append(data)
        ret.sort(key=lambda x: x["sort"])

        pages = SimplePagination(
            items=items, total=total, page=page, per_page=page_size
        )
        return JsonResponse().set_table_info(pages).set_body(ret).ok()
    except Exception as e:
        return JsonResponse().set_msg(f"权限查询失败: {e}").error()


@router.get("/rights/tree")
def get_rights_tree(db: Session = Depends(get_db)):
    # 获取所有权限并构建树结构（与 Flask 版本一致）
    rights_all = db.execute(select(RightsORM)).scalars().all()
    rights_list = [
        {"id": r.id, "pid": r.pid, "label": r.name, "sort": r.sort} for r in rights_all
    ]

    rights_list.sort(key=lambda item: (item["pid"], item["id"]), reverse=True)

    tree_dict: dict[int, list[dict]] = {}
    for rights_dict in rights_list:
        # 如果当前节点已存在于树字典，说明它是父节点，需要挂载子节点
        if rights_dict["id"] in tree_dict:
            rights_dict["children"] = tree_dict[rights_dict["id"]]
            rights_dict["children"].sort(key=lambda item: item["sort"])
            del tree_dict[rights_dict["id"]]

        # 将当前节点归类到对应 pid 的列表
        pid = rights_dict["pid"]
        if pid not in tree_dict:
            tree_dict[pid] = [rights_dict]
        else:
            tree_dict[pid].append(rights_dict)

    data = tree_dict.get(0, [])
    data.sort(key=lambda item: item["sort"])
    return JsonResponse().set_body(data).ok()


@router.post("/create", summary="创建权限")
async def create_rights(
        permission_data: PermissionCreate,
        db: Session = Depends(get_db),
        current_user: UserORM = Depends(get_current_user),
):
    """创建新权限"""

    # 检查权限编码是否已存在
    existing_permission = PermissionCrud.get_by_code(db, permission_data.code)
    if existing_permission:
        return JsonResponse().set_msg("权限编码已存在").failure()

    # 如果指定了父权限，检查父权限是否存在
    if permission_data.pid and permission_data.pid > 0:
        parent_permission = PermissionCrud.get_by_id(db, permission_data.pid)
        if not parent_permission:
            return JsonResponse().set_msg("父权限不存在").failure()

    # 创建权限
    new_permission = PermissionCrud.create(db, permission_data.model_dump())

    return (
        JsonResponse().set_msg("权限创建成功").set_body({"id": new_permission.id}).ok()
    )


@router.put("/update", summary="更新权限")
async def change_rights(
        permission_data: PermissionUpdate,
        db: Session = Depends(get_db),
        current_user: UserORM = Depends(get_current_user),
):
    """更新权限信息"""

    # 检查权限是否存在
    existing_permission = PermissionCrud.get_by_id(db, permission_data.id)
    if not existing_permission:
        return JsonResponse().set_msg("权限不存在").not_found()

    # 如果更新了权限编码，检查新编码是否已被其他权限使用
    if permission_data.code and permission_data.code != existing_permission.code:
        code_exists = PermissionCrud.get_by_code(db, permission_data.code)
        if code_exists and code_exists.id != permission_data.id:
            return JsonResponse().set_msg("权限编码已存在").failure()

    # 如果指定了父权限，检查父权限是否存在且不是自己
    if permission_data.pid is not None and permission_data.pid > 0:
        if permission_data.pid == permission_data.id:
            return JsonResponse(code=400, message="不能将自己设为父权限")
        parent_permission = PermissionCrud.get_by_id(db, permission_data.pid)
        if not parent_permission:
            return JsonResponse(code=400, message="父权限不存在")

    # 更新权限
    update_data = {
        k: v
        for k, v in permission_data.model_dump().items()
        if v is not None and k != "id"
    }
    updated_permission = PermissionCrud.update(db, permission_data.id, update_data)

    return JsonResponse(
        code=200, message="权限更新成功", data={"id": updated_permission.id}
    )


@router.delete("/delete/{permission_id}", summary="删除权限")
async def delete_rights(
        permission_id: int,
        db: Session = Depends(get_db),
        current_user: UserORM = Depends(get_current_user),
):
    """删除权限"""

    # 检查权限是否存在
    permission = PermissionCrud.get_by_id(db, permission_id)
    if not permission:
        return JsonResponse(code=404, message="权限不存在")

    # 检查是否有子权限
    if PermissionCrud.has_children(db, permission_id):
        return JsonResponse(code=400, message="该权限下存在子权限，无法删除")

    # 检查是否有角色关联
    if PermissionCrud.has_associated_roles(db, permission_id):
        return JsonResponse(code=400, message="该权限已被角色使用，无法删除")

    # 删除权限
    PermissionCrud.delete(db, permission_id)

    return JsonResponse(code=200, message="权限删除成功")


@router.post("/batch_delete", summary="批量删除权限")
async def batch_delete_rights(
        batch_data: BatchDelete,
        db: Session = Depends(get_db),
        current_user: UserORM = Depends(get_current_user),
):
    """批量删除权限"""

    # 检查所有权限是否存在
    for permission_id in batch_data.ids:
        permission = PermissionCrud.get_by_id(db, permission_id)
        if not permission:
            return JsonResponse(code=404, message=f"权限ID {permission_id} 不存在")

        # 检查是否有子权限
        if PermissionCrud.has_children(db, permission_id):
            return JsonResponse(
                code=400, message=f"权限ID {permission_id} 下存在子权限，无法删除"
            )

        # 检查是否有角色关联
        if PermissionCrud.has_associated_roles(db, permission_id):
            return JsonResponse(
                code=400, message=f"权限ID {permission_id} 已被角色使用，无法删除"
            )

    # 批量删除权限
    PermissionCrud.batch_delete(db, batch_data.ids)

    return JsonResponse(code=200, message="权限批量删除成功")


@router.post("/rights/production")
def production_rights(current_user: UserORM = Depends(get_current_user)):
    """
    获取当前用户的生产环境权限数据（需要认证）
    """
    data = current_user.as_json()
    data["role_name"] = [role.name for role in current_user.role_list]
    data["role_code"] = [role.code for role in current_user.role_list]
    data["permission_code"] = list(
        {
            permission.code
            for role in current_user.role_list
            for permission in role.rights_list
            if permission.code
        }
    )
    return JsonResponse().set_body(data).set_msg("获取个人数据成功").ok()
