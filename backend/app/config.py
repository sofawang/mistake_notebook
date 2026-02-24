from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # 应用配置
    APP_NAME: str = "错题本系统"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # 数据库配置
    DATABASE_URL: str = "mysql+pymysql://root:password@localhost:3306/mistake_notebook"

    # JWT配置
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7天

    # AI模型配置 (支持OpenAI兼容模式)
    AI_API_KEY: str = "1676eeff66224d058d277f834d6f4090.d8pZapg2ZWhaVSBi"
    AI_BASE_URL: str = "https://open.bigmodel.cn/api/paas/v4"
    AI_MODEL: str = "glm-4.6v"

    # OCR配置 (可选，如果使用智谱的OCR服务)
    OCR_API_KEY: Optional[str] = None
    OCR_BASE_URL: Optional[str] = None

    # 文件上传配置
    UPLOAD_DIR: str = "uploads"
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS: set = {".jpg", ".jpeg", ".png", ".gif"}

    class Config:
        env_file = ".env"


settings = Settings()
