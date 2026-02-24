import time
import logging
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

access_logger = logging.getLogger("access")
app_logger = logging.getLogger(__name__)


class LoggingMiddleware(BaseHTTPMiddleware):
    """请求日志中间件"""

    def __init__(self, app: ASGIApp):
        super().__init__(app)

    async def dispatch(self, request: Request, call_next):
        # 记录请求开始时间
        start_time = time.time()

        # 获取请求信息
        method = request.method
        url = str(request.url)
        client_host = request.client.host if request.client else "unknown"

        # 获取用户信息（如果已认证）
        user_id = "anonymous"
        if hasattr(request.state, "user"):
            user_id = getattr(request.state.user, "id", "anonymous")

        try:
            # 处理请求
            response = await call_next(request)

            # 计算处理时间
            process_time = time.time() - start_time

            # 记录访问日志
            access_logger.info(
                f"{client_host} - user:{user_id} - {method} {url} - "
                f"status:{response.status_code} - {process_time:.3f}s"
            )

            # 添加处理时间到响应头
            response.headers["X-Process-Time"] = str(process_time)

            return response

        except Exception as e:
            # 计算处理时间
            process_time = time.time() - start_time

            # 记录错误
            app_logger.error(
                f"请求处理失败: {method} {url} - user:{user_id} - "
                f"error:{str(e)} - {process_time:.3f}s",
                exc_info=True
            )

            # 记录访问日志（错误）
            access_logger.error(
                f"{client_host} - user:{user_id} - {method} {url} - "
                f"status:500 - error:{str(e)} - {process_time:.3f}s"
            )

            raise
