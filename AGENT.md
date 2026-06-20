# AGENT Notes

## 当前目标

把后端收敛成更标准的 FastAPI 分层项目：

- 顶层按 `apps/core` 和 `apps/system` 划分
- 模块内按 `api / schemas / models / repositories / services` 分层
- 路由层只做参数接收、依赖注入和响应返回
- 业务逻辑集中在 service
- 数据访问集中在 repository
- 共享基础设施放在 `apps/core`

## 当前状态

- `apps/system` 已整理为 `api / schemas / models / repositories / services`
- `apps/core` 已包含 `config / database / security / exceptions / logging / deps / response_models`
- 主路由已按复数 REST 风格收敛到 `/users`、`/roles`、`/permissions`、`/departments`、`/dicts`
- 初始化流程已改为 `alembic upgrade head + scripts/seed_data.py + scripts/bootstrap_db.py`
- `scripts/init_db.py` 和 `scripts/init_script.py` 已移除
- 核心模型、服务、仓储仍在继续收敛到统一命名和统一异常/响应约定
- API 文档声明覆盖主干接口，优先使用 `response_model / status_code / summary / description`
- 本地种子数据与 Flask 项目保持一致：22 条权限、3 个角色、2 个部门、1 个默认用户

## 运行与验证

- 创建应用校验：`uv run python -c "from apps import app; print('routes', len(app.routes))"`
- 语法校验：`uv run python -m py_compile <files>`
- 测试入口：`uv run pytest`
- 种子数据：`uv run python scripts/seed_data.py`
- 重建数据库：`uv run python scripts/bootstrap_db.py --drop`

## 继续收尾的重点

### 管理接口鉴权

- 所有管理接口先统一要求登录
- 登录、注册、OAuth 登录、刷新 token 等公开接口单独保留
- 后续用 `require_permission("ums:xxx")` 承接按钮级权限

### Token 与安全配置

- `create_access_token()` 的过期时间按分钟语义处理
- OAuth 登录返回保持 `Bearer <token>` 格式
- `SECRET_KEY` 在生产环境必须来自稳定环境变量
- CORS 从配置读取允许域名，区分 local / staging / production

### 异常处理

- 路由层尽量不包通用 `try/except Exception`
- 业务异常继续收敛到 `apps/core/exceptions.py`
- 未知异常只记录详细日志，响应给前端固定错误信息
- 认证失败、权限不足、资源不存在继续区分语义

### 响应模型

- 主要接口继续补齐 `response_model`
- 成功响应、分页响应继续保持类型化
- 新增接口直接复用现有响应约定

### ORM 与 schema 解耦

- 主链路继续减少对 `as_json()` 的依赖
- 输出结构交给 schema
- ORM 只保留数据映射职责

### 数据库基础设施

- `apps/core/database.py` 继续保持薄层
- 只保留 `Base / engine / SessionLocal / get_db`
- 数据迁移继续使用 Alembic
- 后续迁移优先用显式 `op.create_table / op.add_column`
- 初始化数据和结构迁移保持分离

### repository / service 收敛

- 继续减少重复的创建、更新、删除模板
- 继续清理历史 SQL 片段和边缘兼容写法
- 保持 repository 与 service 的职责边界
- 事务边界继续向 service 或 Unit of Work 收敛
- repository 优先负责 `add / delete / query / flush`

### 启动与初始化

- 启动阶段只做应用装配
- 数据迁移走 Alembic
- 初始化数据走独立脚本

### 工程质量

- 增加 `ruff` 并配置 `ruff check / ruff format`
- 补 `TestClient` 级别接口冒烟测试
- 覆盖登录、获取菜单、用户列表、角色授权、权限树
- 使用临时 sqlite 数据库和种子数据 fixture

### 上传与查询性能

- 上传接口继续补文件大小、扩展名、MIME 类型和目录配置约束
- 当前用户、菜单权限、用户详情等高频链路优先使用 `selectinload`
- 高频字段继续评估索引：`mobile`、`username`、`role.code`、`permission.code`

## 下一步建议

1. 给管理接口补齐登录鉴权
2. 修正 token 过期时间和 OAuth token 返回格式
3. 收紧生产环境 `SECRET_KEY`、CORS、未知异常响应
4. 引入 `ruff` 并格式化当前代码
5. 补第一批接口冒烟测试
6. 重构事务边界，明确 commit / rollback 归属
7. 把权限码依赖落到核心管理接口
8. 后续迁移改为显式 Alembic 操作
