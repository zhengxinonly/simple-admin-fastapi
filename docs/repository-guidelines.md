# Repository 规范

## 目标

本文档定义当前项目的 repository 层团队规范。

本项目当前明确采用：

- `BaseRepository + classmethod`
- `service` 负责业务逻辑
- `repository` 负责数据库访问
- `api` 不直接拼数据库查询细节

这套规范的目标不是追求抽象复杂度，而是保证：

- 风格统一
- 查询边界清晰
- CRUD 模板可复用
- 后续维护成本可控

## 适用范围

适用于：

- `apps/system/repositories/*`
- 后续新增业务模块，例如：
  - `apps/admin/repositories/*`
  - `apps/course/repositories/*`

不适用于：

- `api` 层
- `service` 层
- `schemas` 层

## 当前标准模式

推荐结构：

```python
from sqlalchemy import select
from sqlalchemy.orm import Session

from apps.system.models import User
from .base import BaseRepository


class UserRepository(BaseRepository):
    _orm = User

    @classmethod
    def find_by_mobile(cls, db: Session, mobile: str) -> User | None:
        return cls.get_by_field(db, "mobile", mobile)
```

约定：

- repository 使用 `classmethod`
- repository 必须设置 `_orm`
- 所有数据库访问都显式接收 `db: Session`
- 通用 CRUD 优先复用 `BaseRepository`

## 职责边界

repository 只负责：

- 查询数据库
- 持久化数据
- 批量删除、分页、关联查询
- 返回 ORM 对象或简单数据结构

repository 不负责：

- 业务规则判断
- HTTP 异常语义
- 响应 schema 组装
- 返回 `JsonResponse`
- 权限校验
- 复杂树结构之外的业务拼装

### 例子

应该放在 repository：

- `find_by_mobile`
- `get_by_code`
- `paginate`
- `assign_permissions`
- `has_users`

不应该放在 repository：

- “手机号已存在，抛 400”
- “角色不存在，抛 404”
- “返回给前端的字段结构”
- “当前用户是否允许操作”

这些应该放在 `service`。

## BaseRepository 使用规范

当前可优先复用的基类能力：

- `query()`
- `count()`
- `paginate()`
- `get_by_id()`
- `get_by_field()`
- `apply_updates()`
- `commit()`
- `rollback()`
- `commit_and_refresh()`
- `create_instance()`
- `update_instance()`
- `delete_instance()`
- `delete_by_id()`
- `batch_delete_by_ids()`
- `exec_text_sql()`

### 推荐写法

创建：

```python
@classmethod
def create(cls, db: Session, data: dict) -> User:
    return cls.create_instance(db, data)
```

更新：

```python
@classmethod
def update(cls, db: Session, user_id: int, data: dict) -> User | None:
    user = cls.get_by_id(db, user_id)
    if not user:
        return None
    return cls.update_instance(db, user, data)
```

删除：

```python
@classmethod
def delete(cls, db: Session, user_id: int) -> bool:
    return cls.delete_by_id(db, user_id)
```

批量删除：

```python
@classmethod
def batch_delete(cls, db: Session, ids: list[int]) -> dict[str, int]:
    return cls.batch_delete_by_ids(db, ids)
```

## 查询规范

### 1. 优先使用 `select(...)`

推荐：

```python
q = select(User).where(User.mobile == mobile)
return db.execute(q).scalar_one_or_none()
```

不推荐：

```python
db.query(User).filter(User.mobile == mobile).first()
```

原因：

- 和当前项目其余代码更一致
- 更贴近 SQLAlchemy 2 风格
- 便于后续统一迁移

### 2. 简单字段查询优先走 `get_by_field`

推荐：

```python
return cls.get_by_field(db, "code", code)
```

不推荐每个 repository 都重复写一遍同样模板。

### 3. 分页统一走 `paginate`

推荐：

```python
return cls.paginate(db, where=conditions, order_by=User.create_at.desc(), page=page, per_page=size)
```

不要每个 repository 自己重新拼 total 和 items。

### 4. 查询条件单独收口

对于列表页筛选，推荐提供 `search_where()`：

```python
@classmethod
def search_where(cls, name: str | None = None):
    conditions = []
    if name:
        conditions.append(cls._orm.name.like(f"%{name}%"))
    return conditions
```

这样 service 和 api 不需要了解 ORM 字段细节。

## 事务规范

### 1. 通常由 repository 自己提交

当前项目约定下：

- `create/update/delete/batch_delete` 默认在 repository 内部完成 `commit`
- 成功时返回 ORM 或结果结构

### 2. 不要再写重复的模板异常处理

不推荐：

```python
try:
    ...
    db.commit()
except Exception as e:
    db.rollback()
    raise e
```

原因：

- `raise e` 会破坏原始 traceback
- 模板代码太多
- 当前项目已经把大量这类写法收掉了

优先方案：

- 简单 CRUD 直接复用 `BaseRepository`
- 特例逻辑只在必要时显式 `commit()` / `rollback()`

### 3. 只有多步写操作才保留显式事务控制

例如：

- 角色权限重建
- 多张表关联写入
- 文本 SQL + ORM 混合写入

这类可以保留显式事务代码，但要尽量写得集中、短小。

## 文本 SQL 规范

### 1. 能用 ORM 就先用 ORM

优先使用：

- `select(...)`
- relationship
- `where(...)`

### 2. 文本 SQL 属于例外，不是默认方式

适用于：

- 旧表结构兼容
- 复杂关联表批量操作
- ORM 写法明显更差的场景

### 3. 文本 SQL 统一走 `exec_text_sql`

推荐：

```python
cls.exec_text_sql(db, sql, params).all()
```

不要每个文件重复写：

```python
db.execute(text(sql), params)
```

### 4. 参数必须绑定，不拼接用户输入

推荐：

```python
sql = "select * from foo where id = :id"
cls.exec_text_sql(db, sql, {"id": foo_id})
```

禁止：

```python
sql = f"select * from foo where id = {foo_id}"
```

## 返回值规范

### 1. 单对象查询

- 找到：返回 ORM 对象
- 找不到：返回 `None`

### 2. 删除

- 成功：返回 `True`
- 找不到：返回 `False`

### 3. 批量删除

统一返回：

```python
{"deleted": 3, "requested": 5}
```

不要一部分返回 `True`，一部分返回 `dict`。

### 4. repository 不返回 `HTTPException`

错误语义统一由 service 决定。

## 命名规范

repository 文件名：

- `user.py`
- `role.py`
- `department.py`

repository 类名：

- `UserRepository`
- `RoleRepository`
- `DepartmentRepository`

常用方法命名：

- `get_by_id`
- `get_by_field`
- `get_by_code`
- `find_by_mobile`
- `search_where`
- `paginate_root`
- `list_by_code`
- `batch_delete`

避免模糊命名：

- `handle_data`
- `process`
- `do_query`
- `get_info`

## service 与 repository 的协作规范

推荐流程：

```text
api -> service -> repository
```

service 应该做：

- 存在性校验
- 唯一性校验
- 业务错误语义
- 组合多个 repository

repository 应该做：

- 真正查库
- 真正写库
- 返回 ORM / 原始结果

### 例子

推荐：

```python
user = UserRepository.find_by_mobile(db, mobile)
if user:
    raise HTTPException(status_code=400, detail="手机号已存在")
```

不推荐在 repository 里直接：

```python
if user:
    raise HTTPException(...)
```

## 新增 repository 的最低要求

新增一个 repository 时，至少满足：

1. 定义 `_orm`
2. 通用 CRUD 尽量复用 `BaseRepository`
3. 不引入新的 repository 风格
4. 不在 repository 里抛 HTTP 异常
5. 不在 repository 里拼响应 schema

## 当前项目的实际结论

当前阶段，项目**继续保留 `BaseRepository + classmethod`** 作为团队标准。

原因：

- 已经完成一轮大范围统一
- service 层已围绕这套接口稳定调用
- 当前主要收益来自“继续减少特例实现”，而不是“再换一种 repository 范式”

所以后续原则是：

- 不再引入实例式 repository
- 不再引入函数式 repository
- 继续在当前模式内收敛和清理

## 后续可继续改进的方向

- 继续减少 repository 中的历史 SQL 片段
- 进一步统一查询风格到 SQLAlchemy 2 风格
- 评估 `ClassProperty` 和 `_init_q` 是否还能继续简化
- 如果未来要换 repository 范式，必须整仓一次性迁移，不允许新旧混用
