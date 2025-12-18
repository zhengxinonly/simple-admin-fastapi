from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from apps.core.utils.responses import JsonResponse
from apps.system.orms import DepartmentORM
from apps.core.extensions.db import get_db
from apps.system.model.department import DepartmentCreate, DepartmentUpdate
from apps.system.model.common import BatchDelete
from apps.system.crud import DepartmentCrud


router = APIRouter(prefix="/api/v1", tags=["department"])


@router.get("/department")
def department_list(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=200),
    db: Session = Depends(get_db),
):
    try:
        # 使用仓库统一分页查询顶级部门
        pages = DepartmentCrud.paginate(
            db,
            where=[DepartmentORM.pid == 0],
            order_by=DepartmentORM.sort.asc(),
            page=page,
            per_page=size,
        )
        items = pages.items

        # Build tree table data
        ret = []
        for item in items:
            data = item.as_json()
            data["children"] = []
            for child in item.children:
                child_data = child.as_json()
                if child.children:
                    child_data["children"] = [sub.as_json() for sub in child.children]
                    child_data["children"].sort(key=lambda x: x["sort"])
                    child_data["isParent"] = True
                data["children"].append(child_data)
                data["isParent"] = True
            data["children"].sort(key=lambda x: x["sort"])
            ret.append(data)
        ret.sort(key=lambda x: x["sort"])

        return JsonResponse().set_table_info(pages).set_body(ret).ok()
    except Exception as e:
        return JsonResponse().set_msg(f"部门查询失败: {e}").error()


@router.get("/department/tree_select")
def get_department_tree(db: Session = Depends(get_db)):
    ret = []
    items = DepartmentCrud.list_top_level(db)

    for item in items:
        data = {"value": item.id, "label": item.name, "children": []}
        if item.children:
            data["isParent"] = True
        for child in item.children:
            child_data = {"value": child.id, "label": child.name, "children": []}
            if child.children:
                child_data["isParent"] = True
            for son in child.children:
                son_data = {"value": son.id, "label": son.name}
                child_data["children"].append(son_data)
            data["children"].append(child_data)
        ret.append(data)
    return JsonResponse().set_body(ret).ok()


@router.post("/department")
def create_department(body: DepartmentCreate, db: Session = Depends(get_db)):
    try:
        department = DepartmentCrud.create(db, body.model_dump())
        return JsonResponse().set_msg("新增部门成功").ok()
    except Exception as e:
        return JsonResponse().set_msg(f"新增部门失败: {e}").error()


@router.put("/department")
def update_department(body: DepartmentUpdate, db: Session = Depends(get_db)):
    try:
        rid = body.id
        data = body.model_dump()
        data.pop("id", None)
        data.pop("update_at", None)

        department_obj = DepartmentCrud.update(db, rid, data)
        if not department_obj:
            return JsonResponse().set_msg("部门不存在").failure()

        return JsonResponse().set_msg("修改部门成功").ok()
    except Exception as e:
        return JsonResponse().set_msg(f"修改部门失败: {e}").error()


@router.delete("/department/{rid}")
def delete_department(rid: int, db: Session = Depends(get_db)):
    try:
        success = DepartmentCrud.delete(db, rid)
        if not success:
            return JsonResponse().set_msg("部门不存在").failure()
        # 与 Flask 文案保持一致
        return JsonResponse().set_msg("删除删除成功").ok()
    except Exception as e:
        return JsonResponse().set_msg(f"删除部门失败: {e}").error()


@router.delete("/department/batch")
def batch_delete_department(body: BatchDelete, db: Session = Depends(get_db)):
    try:
        ids = body.ids
        result = DepartmentCrud.batch_delete(db, ids)
        return JsonResponse().set_body(result).set_msg("批量删除部门成功").ok()
    except Exception as e:
        return JsonResponse().set_msg(f"批量删除部门失败: {e}").error()
