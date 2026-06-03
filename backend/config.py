"""
配置文件
负责读取项目根目录的 api-key.txt 获取 DeepSeek API Key，
以及管理数据库连接、大模型参数等配置项。
"""

import os
from pathlib import Path

# ==================== 项目根目录 ====================
# backend/config.py 的上两级目录即为项目根目录
PROJECT_ROOT = Path(__file__).resolve().parent.parent


# ==================== API Key ====================
def load_api_key() -> str:
    """从项目根目录的 api-key.txt 文件中读取 DeepSeek API Key"""
    key_file = PROJECT_ROOT / "api-key.txt"
    if not key_file.exists():
        raise FileNotFoundError(
            f"未找到 api-key.txt 文件，请在项目根目录创建该文件并写入 DeepSeek API Key。\n"
            f"预期路径: {key_file}"
        )
    with open(key_file, "r", encoding="utf-8") as f:
        key = f.read().strip()
    if not key or key == "sk-your-deepseek-api-key-here":
        raise ValueError(
            "api-key.txt 中的 Key 无效，请替换为真实的 DeepSeek API Key。"
        )
    return key


# ==================== DeepSeek 大模型配置 ====================
DEEPSEEK_API_KEY = load_api_key()
DEEPSEEK_BASE_URL = "https://api.deepseek.com"
DEEPSEEK_MODEL = "deepseek-chat"  # 可切换为 deepseek-reasoner

# Token 上限（DeepSeek 上下文窗口为 64K，这里保留安全余量）
MAX_CONTEXT_TOKENS = 60000
# 单条消息最大 Token 数（用于截断）
MAX_MESSAGE_TOKENS = 4000
# 返回的最大 Token 数
MAX_RESPONSE_TOKENS = 4096
# 对话温度
TEMPERATURE = 0.7


# ==================== MySQL 数据库配置 ====================
# 请根据实际环境修改以下配置
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "your_password")
DB_NAME = os.getenv("DB_NAME", "ai_chat_assistant")

# SQLAlchemy 连接字符串
DATABASE_URL = (
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    "?charset=utf8mb4"
)


# ==================== 服务配置 ====================
API_HOST = os.getenv("API_HOST", "127.0.0.1")
API_PORT = int(os.getenv("API_PORT", "8000"))
