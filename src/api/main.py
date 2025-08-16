"""
FastAPI 主应用
"""

import logging
import time

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .routes import chat_router, task_router, tool_router

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

# 创建FastAPI应用
app = FastAPI(
    title="AI Agent API",
    description="一个功能完整的AI Agent系统API",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境中应该限制
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 添加请求日志中间件
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()

    # 记录请求
    logging.info(f"Request: {request.method} {request.url}")

    # 处理请求
    response = await call_next(request)

    # 记录响应时间
    process_time = time.time() - start_time
    logging.info(f"Response: {response.status_code} - {process_time:.3f}s")

    return response

# 添加异常处理
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logging.error(f"Global exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": str(exc),
            "path": str(request.url)
        }
    )

# 健康检查端点
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "version": "0.1.0"
    }

# 根端点
@app.get("/")
async def root():
    return {
        "message": "AI Agent API",
        "version": "0.1.0",
        "docs": "/docs",
        "health": "/health"
    }

# 注册路由
app.include_router(chat_router, prefix="/api/v1/chat", tags=["chat"])
app.include_router(task_router, prefix="/api/v1/task", tags=["task"])
app.include_router(tool_router, prefix="/api/v1/tool", tags=["tool"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
