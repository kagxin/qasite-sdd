"""FastAPI application entry point for QASite MVP."""

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.middleware.cors import setup_cors
from app.api import auth, questions, answers, votes, users, tags

app = FastAPI(
    title="QASite API",
    description="问答网站 MVP API",
    version="0.1.0",
    redirect_slashes=False,
)

# Setup CORS
setup_cors(app)

# Include routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["认证"])
app.include_router(questions.router, prefix="/api/v1/questions", tags=["问题"])
app.include_router(answers.router, prefix="/api/v1", tags=["回答"])
app.include_router(votes.router, prefix="/api/v1/votes", tags=["投票"])
app.include_router(users.router, prefix="/api/v1/users", tags=["用户"])
app.include_router(tags.router, prefix="/api/v1/tags", tags=["标签"])


@app.get("/api/v1/health")
async def health_check():
    """健康检查端点"""
    return {"status": "ok"}


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """全局异常处理器"""
    return JSONResponse(
        status_code=500,
        content={"error": {"code": "INTERNAL_ERROR", "message": "服务器内部错误"}},
    )
