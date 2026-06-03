"""
会话管理路由模块
提供会话的创建、列表查询、删除等接口。
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import Session as SessionModel
from backend.schemas import (
    SessionCreateRequest,
    SessionResponse,
    SessionListResponse,
    DeleteResponse,
)

# 创建路由，设置 tags 用于 Apifox 分组显示
router = APIRouter(prefix="/api/sessions", tags=["会话管理"])


@router.post(
    "/create",
    response_model=SessionResponse,
    summary="创建新会话",
    description="创建一个新的对话会话，默认标题为「新对话」。",
)
def create_session(
    request: SessionCreateRequest,
    db: Session = Depends(get_db),
):
    """
    创建会话接口

    - **user_id**: 用户ID（默认1=游客）
    - **title**:   会话标题（可选，默认「新对话」）
    """
    session = SessionModel(
        user_id=request.user_id,
        title=request.title,
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


@router.get(
    "/list",
    response_model=SessionListResponse,
    summary="获取会话列表",
    description="获取当前用户的所有会话列表，按最后活跃时间降序排列。",
)
def list_sessions(
    user_id: int = 1,
    db: Session = Depends(get_db),
):
    """
    会话列表接口

    - **user_id**: 用户ID（默认1=游客），可通过查询参数传入
    """
    sessions = (
        db.query(SessionModel)
        .filter(SessionModel.user_id == user_id)
        .order_by(SessionModel.updated_at.desc())
        .all()
    )
    return SessionListResponse(
        sessions=sessions,
        total=len(sessions),
    )


@router.delete(
    "/delete/{session_id}",
    response_model=DeleteResponse,
    summary="删除会话",
    description="删除指定会话及其所有关联消息（级联删除，不可恢复）。",
)
def delete_session(
    session_id: int,
    db: Session = Depends(get_db),
):
    """
    删除会话接口

    - **session_id**: 要删除的会话ID（路径参数）
    """
    session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail=f"会话 {session_id} 不存在")

    db.delete(session)
    db.commit()
    return DeleteResponse(success=True, message=f"会话 {session_id} 已删除")
