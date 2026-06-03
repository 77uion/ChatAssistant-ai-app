"""
对话业务逻辑服务
处理多轮对话、上下文拼接、超长自动截断、消息持久化等核心逻辑。
"""

from typing import List, Dict

from sqlalchemy.orm import Session as DBSession

from backend.config import MAX_CONTEXT_TOKENS
from backend.models import Session as SessionModel, Message
from backend.services.llm_client import chat_completion
from backend.utils.token_counter import estimate_tokens, count_messages_tokens


def build_context_messages(
    db: DBSession,
    session_id: int,
    current_message: str,
    max_tokens: int = MAX_CONTEXT_TOKENS,
) -> List[Dict[str, str]]:
    """
    构建发送给大模型的完整上下文消息列表。

    策略:
    1. 从数据库加载该会话的历史消息（按时间升序）
    2. 将当前用户消息追加到末尾
    3. 从最早的消息开始逐步截断，直到总 Token 数不超过上限
    4. 保证至少保留当前消息不被截断

    参数:
        db:              数据库会话
        session_id:      会话ID
        current_message: 当前用户最新消息
        max_tokens:      Token 上限

    返回:
        截断后的消息列表，可直接传给大模型 API
    """
    # 查询历史消息（按时间升序）
    history_messages = (
        db.query(Message)
        .filter(Message.session_id == session_id)
        .order_by(Message.created_at.asc())
        .all()
    )

    # 构造完整消息列表，追加当前用户消息
    all_messages = [
        {"role": msg.role, "content": msg.content}
        for msg in history_messages
    ]
    all_messages.append({"role": "user", "content": current_message})

    # 超长截断：从最早的消息开始删除，直到 Token 数不超上限
    total_tokens = count_messages_tokens(all_messages)
    while total_tokens > max_tokens and len(all_messages) > 1:
        removed = all_messages.pop(0)
        total_tokens -= estimate_tokens(removed["content"]) + 4

    return all_messages


def process_chat(
    db: DBSession,
    session_id: int,
    user_message: str,
) -> Dict:
    """
    处理一轮对话的完整流程:
    1. 保存用户消息到数据库
    2. 构建上下文（含历史消息 + 自动截断）
    3. 调用大模型 API
    4. 保存 AI 回复到数据库
    5. 更新会话活跃时间，首轮对话自动生成标题

    参数:
        db:           数据库会话
        session_id:   会话ID
        user_message: 用户消息内容

    返回:
        {"session_id": int, "reply": str, "message_id": int}
    """
    # --- Step 1: 保存用户消息到数据库 ---
    user_msg = Message(
        session_id=session_id,
        role="user",
        content=user_message,
        token_count=estimate_tokens(user_message),
    )
    db.add(user_msg)
    db.flush()  # 先 flush 以便后续查询能获取到该消息

    # --- Step 2: 构建上下文消息列表 ---
    context_messages = build_context_messages(db, session_id, user_message)

    # --- Step 3: 调用大模型 API ---
    try:
        ai_reply = chat_completion(context_messages)
    except Exception as e:
        db.rollback()  # API 调用失败时回滚用户消息
        raise e

    # --- Step 4: 保存 AI 回复到数据库 ---
    ai_msg = Message(
        session_id=session_id,
        role="assistant",
        content=ai_reply,
        token_count=estimate_tokens(ai_reply),
    )
    db.add(ai_msg)

    # --- Step 5: 更新会话信息 ---
    session = db.query(SessionModel).filter(SessionModel.id == session_id).first()
    if session:
        # 自动生成会话标题：首轮对话取用户消息前 30 字作标题
        message_count = (
            db.query(Message)
            .filter(Message.session_id == session_id)
            .count()
        )
        if message_count <= 2 and session.title == "新对话":
            new_title = user_message[:30].replace("\n", " ")
            session.title = new_title if new_title else "新对话"

    db.commit()

    return {
        "session_id": session_id,
        "reply": ai_reply,
        "message_id": ai_msg.id,
    }


def get_session_messages(
    db: DBSession,
    session_id: int,
    limit: int = 100,
) -> List[Dict]:
    """
    获取指定会话的消息记录。

    参数:
        db:         数据库会话
        session_id: 会话ID
        limit:      最大返回条数

    返回:
        消息列表，每条消息含 id / role / content / created_at 等字段
    """
    messages = (
        db.query(Message)
        .filter(Message.session_id == session_id)
        .order_by(Message.created_at.asc())
        .limit(limit)
        .all()
    )
    return [
        {
            "id": msg.id,
            "session_id": msg.session_id,
            "role": msg.role,
            "content": msg.content,
            "token_count": msg.token_count,
            "created_at": msg.created_at.isoformat(),
        }
        for msg in messages
    ]
