"""
Pydantic 请求/响应模型定义
用于 FastAPI 接口参数校验、序列化与 Apifox 文档生成。
"""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


# ==================== 会话相关 ====================

class SessionCreateRequest(BaseModel):
    """创建会话 - 请求体"""
    user_id: int = Field(default=1, description="用户ID，默认使用游客用户(1)")
    title: str = Field(default="新对话", max_length=255, description="会话标题")


class SessionResponse(BaseModel):
    """会话信息 - 响应体"""
    id: int = Field(..., description="会话ID")
    user_id: int = Field(..., description="用户ID")
    title: str = Field(..., description="会话标题")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="最后活跃时间")

    class Config:
        from_attributes = True  # 允许从 ORM 对象转换


class SessionListResponse(BaseModel):
    """会话列表 - 响应体"""
    sessions: List[SessionResponse] = Field(default_factory=list, description="会话列表")
    total: int = Field(default=0, description="总数")

    class Config:
        from_attributes = True


# ==================== 消息相关 ====================

class MessageResponse(BaseModel):
    """消息记录 - 响应体"""
    id: int = Field(..., description="消息ID")
    session_id: int = Field(..., description="会话ID")
    role: str = Field(..., description="角色: user / assistant")
    content: str = Field(..., description="消息内容")
    token_count: int = Field(default=0, description="Token数量")
    created_at: datetime = Field(..., description="发送时间")

    class Config:
        from_attributes = True


# ==================== 对话相关 ====================

class ChatRequest(BaseModel):
    """发送消息 - 请求体"""
    session_id: int = Field(..., gt=0, description="会话ID")
    message: str = Field(..., min_length=1, max_length=10000, description="用户消息内容")

    class Config:
        json_schema_extra = {
            "example": {
                "session_id": 1,
                "message": "你好，请介绍一下你自己"
            }
        }


class ChatResponse(BaseModel):
    """AI 回复 - 响应体"""
    session_id: int = Field(..., description="会话ID")
    reply: str = Field(..., description="AI回复内容")
    message_id: int = Field(..., description="AI回复消息ID")


# ==================== 通用响应 ====================

class DeleteResponse(BaseModel):
    """删除操作 - 响应体"""
    success: bool = Field(..., description="是否成功")
    message: str = Field(default="操作成功", description="提示信息")
