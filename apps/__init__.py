from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from apps.system.apis.passport_api import router as auth_router
from apps.system.apis.user_api import router as user_router
from apps.system.apis.role_api import router as role_router
from apps.system.apis.department_api import router as department_router
from apps.system.apis.area_api import router as area_router
from apps.system.apis.rights_api import router as rights_router
from apps.system.apis.dict_api import router as dict_router
from apps.system.apis.upload_api import router as upload_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database tables and data on application startup"""
    try:
        from scripts.init_script import init_db
        print("Initializing database...")
        init_db()
        print("Database initialization completed!")
    except Exception as e:
        print(f"Database initialization failed: {e}")
        # We don't want to stop the application if initialization fails
        # In production, you might want to handle this differently
        pass
    
    yield
    
    # Cleanup (if needed) would go here
    print("Application shutting down...")

app = FastAPI(title="simple-admin-fastapi", version="0.1.0", docs_url="/docs", lifespan=lifespan)

# 基础 CORS 配置（与开发一致，后续可收敛到具体域名）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册已迁移的 FastAPI 路由模块
app.include_router(auth_router)
app.include_router(user_router)
app.include_router(role_router)
app.include_router(department_router)
app.include_router(area_router)
app.include_router(rights_router)
app.include_router(dict_router)
app.include_router(upload_router)