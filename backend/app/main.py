from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import logging
from app.config import settings
from app.api import auth, mistakes, practice, statistics
from app.logger import setup_logger
from app.middleware import LoggingMiddleware

# 初始化日志系统
setup_logger()
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG
)

logger.info(f"启动 {settings.APP_NAME} v{settings.APP_VERSION}")

# 添加日志中间件（在CORS之前）
app.add_middleware(LoggingMiddleware)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

logger.info("中间件配置完成")

# 静态文件服务（图片访问）
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

# 注册路由
app.include_router(auth.router)
app.include_router(mistakes.router)
app.include_router(practice.router)
app.include_router(statistics.router)

logger.info("路由注册完成")


@app.get("/")
def root():
    return {
        "message": "错题本系统API",
        "version": settings.APP_VERSION,
        "docs": "/docs"
    }


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.on_event("startup")
async def startup_event():
    """应用启动事件"""
    logger.info("应用启动完成")
    logger.info(f"调试模式: {settings.DEBUG}")
    logger.info(f"数据库: {settings.DATABASE_URL.split('@')[-1] if '@' in settings.DATABASE_URL else 'N/A'}")


@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭事件"""
    logger.info("应用正在关闭...")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
