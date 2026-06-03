"""
FastAPI 应用主入口
启动命令: uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.config import API_HOST, API_PORT
from backend.database import engine, Base
from backend.routers import chat, session


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用生命周期管理
    启动时自动创建数据库表（如果不存在）。
    """
    # 启动时：创建所有表
    Base.metadata.create_all(bind=engine)
    print("✅ 数据库表初始化完成")
    yield
    # 关闭时：清理资源（如果需要）
    print("👋 服务已关闭")


# 创建 FastAPI 应用实例
app = FastAPI(
    title="AI Chat Assistant API",
    description="""
## 轻量化 AI 对话小助手

基于 **DeepSeek 大模型** 的多轮对话 API 服务。

### 核心功能
- 🤖 **AI 对话**: 支持多轮上下文对话，自动拼接历史消息
- ✂️ **智能截断**: 超长对话自动截断，确保不超出 Token 上限
- 💬 **会话管理**: 创建、列表、删除对话会话
- 📝 **消息持久化**: 所有对话记录存入 MySQL 数据库
- 🔑 **密钥安全**: API Key 独立存放，不提交代码仓库

### 技术栈
- **后端框架**: FastAPI
- **数据库**: MySQL + SQLAlchemy ORM
- **大模型**: DeepSeek API (OpenAI 兼容)
- **前端**: Streamlit
""",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",       # Swagger UI (Apifox 可导入)
    redoc_url="/redoc",     # ReDoc
)

# ==================== CORS 跨域配置 ====================
# 允许 Streamlit 前端访问后端 API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境建议限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== 注册路由 ====================
app.include_router(chat.router)
app.include_router(session.router)


# ==================== 根路径 ====================
@app.get("/", tags=["系统"])
def root():
    """服务健康检查"""
    return {
        "service": "AI Chat Assistant API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "redoc": "/redoc",
    }


# ==================== 直接运行入口 ====================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.main:app",
        host=API_HOST,
        port=API_PORT,
        reload=True,
    )
