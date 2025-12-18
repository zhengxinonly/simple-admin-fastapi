from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from apps.core.utils.responses import JsonResponse
from apps.system.orms import DictsORM
from apps.core.extensions.db import get_db
from apps.system.model.dict import DictCreate, DictUpdate
from apps.system.model.common import BatchDelete
from apps.system.crud import DictCrud

router = APIRouter(prefix="/api/v1", tags=["dict"])


@router.get("/dict")
def get_dicts(
        page: int = Query(1, ge=1),
        size: int = Query(10, ge=1, le=200),
        key: Optional[str] = Query(default=None),
        db: Session = Depends(get_db),
):
    try:
        where = []
        if key:
            where.append(DictsORM.key.like(f"%{key}%"))

        pages = DictCrud.paginate(db, where=where, page=page, per_page=size)
        return JsonResponse().set_table(pages).ok()
    except Exception as e:
        return JsonResponse().set_msg(f"查询字典数据失败: {e}").error()


@router.get("/dict/search")
def search_dict(
        dict_code: Optional[str] = Query(default=None),
        db: Session = Depends(get_db),
):
    q = select(DictsORM)
    if dict_code:
        q = q.where(DictsORM.dict_code == dict_code)
    items = db.execute(q).scalars().all()
    rets = [{"label": item.dict_label, "value": item.dict_value} for item in items]
    return JsonResponse().set_msg("获取字典数据成功").set_body(rets).ok()


@router.post("/dict")
def create_dict(body: DictCreate, db: Session = Depends(get_db)):
    try:
        dict_obj = DictCrud.create(db, body.model_dump())
        return JsonResponse().set_msg("新增字典成功").ok()
    except Exception as e:
        return JsonResponse().set_msg(f"新增字典失败: {e}").error()


@router.put("/dict")
def update_dict(body: DictUpdate, db: Session = Depends(get_db)):
    try:
        rid = body.id
        data = body.model_dump(exclude_unset=True)
        data.pop("id", None)
        dict_obj = DictCrud.update(db, rid, data)
        if not dict_obj:
            return JsonResponse().set_msg("字典不存在").failure()
        return JsonResponse().set_msg("修改字典成功").ok()
    except Exception as e:
        return JsonResponse().set_msg(f"修改字典失败: {e}").error()


@router.delete("/dict/{_id}")
def delete_dict(_id: int, db: Session = Depends(get_db)):
    try:
        success = DictCrud.delete(db, _id)
        if not success:
            return JsonResponse().set_msg("字典不存在").failure()
        return JsonResponse().set_msg("删除字典成功").ok()
    except Exception as e:
        return JsonResponse().set_msg(f"删除字典失败: {e}").error()


@router.delete("/dict/batch")
def batch_delete_dict(body: BatchDelete, db: Session = Depends(get_db)):
    try:
        ids = body.ids
        result = DictCrud.batch_delete(db, ids)
        return JsonResponse().set_body(result).set_msg("批量删除字典成功").ok()
    except Exception as e:
        return JsonResponse().set_msg(f"批量删除字典失败: {e}").error()
