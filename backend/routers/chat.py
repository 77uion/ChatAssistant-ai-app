"""
对话路由模块
提供核心的 AI 对话接口。
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.schemas import (
    ChatRequest,
    ChatResponse,
    MessageResponse,
)
from backend.services.chat_service import process_chat, get_session_messages

# 创建路由，设置 tags 用于 Apifox 分组显示
router = APIRouter(prefix="/api/chat", tags=["对话管理"])


@router.post(
    "/send",
    response_model=ChatResponse,
    summary="发送消息",
    description="向指定会话发送消息，AI 将基于上下文历史回复。支持多轮对话，自动拼接上下文并截断超长内容。",
)
def send_message(
    request: ChatRequest,
    db: Session = Depends(get_db),
):
    """
    发送消息接口

    - **session_id**: 会话ID（必填）
    - **message**: 用户消息内容（1~10000字）

    返回 AI 回复内容及消息ID。
    """
    try:
        result = process_chat(db, request.session_id, request.message)
        return ChatResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")


@router.get(
    "/messages/{session_id}",
    response_model=list[MessageResponse],
    summary="获取会话消息记录",
    description="获取指定会话的所有历史消息，按时间升序排列。",
)
def get_messages(
    session_id: int,
    db: Session = Depends(get_db),
):
    """
    获取消息记录接口

    - **session_id**: 会话ID
    """
    messages = get_session_messages(db, session_id)
    return messages
