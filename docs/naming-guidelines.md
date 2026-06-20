# Naming Guidelines

本项目当前统一使用以下命名规范。

## 总原则

- 业务名词优先，技术后缀尽量少。
- 目录表达层次，类名表达业务，方法名表达动作。
- 同一层保持单一风格，不混搭。
- 请求与响应模型显式区分。

## 目录命名

推荐结构：

- `apps/core`
- `apps/<module>/api`
- `apps/<module>/schemas`
- `apps/<module>/models`
- `apps/<module>/repositories`
- `apps/<module>/services`

## ORM 模型命名

推荐使用单数业务名词：

- `User`
- `Role`
- `Department`
- `Permission`
- `DictEntry`
- `Area`

规则：

- 不加 `ORM`
- 不加 `Model`
- 关联表常量使用 `_table`

示例：

- `user_roles_table`
- `user_departments_table`
- `role_permissions_table`

## Schema 命名

请求模型使用 `*Request`，响应模型使用 `*Response`。

推荐：

- `UserCreateRequest`
- `UserUpdateRequest`
- `UserResponse`
- `UserDetailResponse`
- `UserListItem`
- `UserTreeOption`
- `BatchDeleteRequest`
- `BatchDeleteResult`
- `LoginRequest`
- `ChangePasswordRequest`
- `RefreshTokenRequest`
- `AuthUserResponse`
- `AuthLoginResponse`
- `OAuthLoginResponse`

统一规则：

- 输入统一 `*Request`
- 输出统一 `*Response`
- 批量操作显式命名

## Repository 命名

推荐：

- `UserRepository`
- `RoleRepository`
- `PermissionRepository`
- `DepartmentRepository`
- `DictRepository`
- `BaseRepository`

方法命名推荐：

- `get_by_id`
- `get_by_field`
- `get_all`
- `create`
- `update`
- `delete`
- `batch_delete`
- `paginate`

## Service 命名

推荐：

- `UserService`
- `RoleService`
- `PermissionService`
- `DepartmentService`
- `AuthService`
- `UploadService`

方法名优先业务语义：

- `create_user`
- `update_user`
- `list_users`
- `get_user_role_ids`
- `assign_permissions`
- `get_permission_overview`
- `save_order_image`

## API 文件命名

推荐：

- `users.py`
- `roles.py`
- `permissions.py`
- `departments.py`
- `dicts.py`
- `areas.py`
- `uploads.py`
- `auth.py`

## 路由函数命名

函数名和接口行为保持一致。

用户：

- `get_users`
- `create_user`
- `update_user`
- `get_user_detail`
- `get_user_role_ids`
- `get_user_tree_options`

角色：

- `get_roles`
- `get_role_detail`
- `get_role_permission_ids`
- `update_role_permissions`

权限：

- `get_permission_tree_table`
- `get_permission_tree`
- `create_permission`
- `update_permission`
- `delete_permission`
- `get_permission_overview`

认证：

- `signup`
- `login`
- `oauth_login`
- `get_current_user_profile`
- `change_password`
- `refresh_token`

## 路由路径命名

优先使用复数 REST 风格：

- `/users`
- `/roles`
- `/permissions`
- `/departments`
- `/dicts`

资源关系路径示例：

- `/users/{uid}/roles`
- `/roles/{rid}/permissions`
- `/permissions/tree`
- `/permissions/overview`

认证路径示例：

- `/auth/login`
- `/auth/oauth-login`
- `/auth/refresh`
- `/auth/change-password`

## 响应字段命名

对外响应字段尽量语义化：

- `permission_ids`
- `permission_codes`
- `role_ids`
- `department_ids`

## 布尔和状态命名

推荐：

- `is_default`
- `is_enabled`
- `is_active`

## 文件上传命名

推荐：

- `UploadService`
- `UploadOrderImageResponse`
- `DeleteUploadRequest`

方法：

- `save_order_image`
- `delete_uploaded_file`

## 当前项目统一风格

- 目录表达技术层次
- 类名表达业务概念
- 方法名表达动作
- 请求/响应模型显式带 `Request/Response`
- 路由与字段名保持语义一致

