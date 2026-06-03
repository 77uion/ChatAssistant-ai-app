"""
SQLAlchemy ORM 模型定义
对应 MySQL 中的 users、sessions、messages 三张表。
"""

from datetime import datetime

from sqlalchemy import (
    Column, BigInteger, String, Text, Integer, DateTime,
    ForeignKey, Index,
)
from sqlalchemy.orm import relationship

from backend.database import Base


class User(Base):
    """用户表"""
    __tablename__ = "users"

    id = Column(BigInteger, primary_key=True, autoincrement=True, comment="用户主键ID")
    username = Column(String(64), nullable=False, unique=True, comment="用户名")
    password = Column(String(256), nullable=False, default="", comment="密码")
    avatar = Column(String(512), nullable=True, comment="头像URL")
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow, comment="注册时间")
    updated_at = Column(
        DateTime, nullable=False, default=datetime.utcnow,
        onupdate=datetime.utcnow, comment="更新时间"
    )

    # 关系：一个用户有多个会话
    sessions = relationship("Session", back_populates="user", cascade="all, delete-orphan")

    # 索引
    __table_args__ = (
        Index("idx_username", "username"),
    )


class Session(Base):
    """会话表"""
    __tablename__ = "sessions"

    id = Column(BigInteger, primary_key=True, autoincrement=True, comment="会话主键ID")
    user_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, comment="所属用户ID")
    title = Column(String(255), nullable=False, default="新对话", comment="会话标题")
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(
        DateTime, nullable=False, default=datetime.utcnow,
        onupdate=datetime.utcnow, comment="最后活跃时间"
    )

    # 关系
    user = relationship("User", back_populates="sessions")
    messages = relationship("Message", back_populates="session", cascade="all, delete-orphan", order_by="Message.created_at")

    # 索引
    __table_args__ = (
        Index("idx_user_id", "user_id"),
        Index("idx_updated_at", "updated_at"),
    )


class Message(Base):
    """消息记录表"""
    __tablename__ = "messages"

    id = Column(BigInteger, primary_key=True, autoincrement=True, comment="消息主键ID")
    session_id = Column(BigInteger, ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False, comment="所属会话ID")
    role = Column(String(16), nullable=False, comment="角色: user / assistant")
    content = Column(Text, nullable=False, comment="消息内容")
    token_count = Column(Integer, default=0, comment="Token数量（估算）")
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow, comment="发送时间")

    # 关系
    session = relationship("Session", back_populates="messages")

    # 索引
    __table_args__ = (
        Index("idx_session_id", "session_id"),
        Index("idx_created_at", "created_at"),
    )
