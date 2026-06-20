from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from apps.core.exceptions import register_exception_handlers
from apps.core.logging import configure_logging
from apps.system.api import all_routers

configure_logging()

app = FastAPI(title="simple-admin-fastapi", version="0.1.0", docs_url="/docs")
register_exception_handlers(app)

# 基础 CORS 配置（与开发一致，后续可收敛到具体域名）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册业务模块路由
for router in all_routers:
    app.include_router(router)
