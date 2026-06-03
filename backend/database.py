"""
数据库连接模块
使用 SQLAlchemy 管理 MySQL 连接池与 Session。
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from backend.config import DATABASE_URL

# 创建数据库引擎
# pool_size: 连接池大小
# pool_recycle: 连接回收时间（秒），防止 MySQL 8小时断开
# echo: 设为 True 可打印 SQL 日志（调试用）
engine = create_engine(
    DATABASE_URL,
    pool_size=10,
    pool_recycle=3600,
    echo=False,
    # 连接池预检测，确保连接有效
    pool_pre_ping=True,
)

# 创建 Session 工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# ORM 基类
Base = declarative_base()


def get_db():
    """
    FastAPI 依赖注入：获取数据库 Session。
    请求结束后自动关闭 Session，归还连接到连接池。

    用法:
        @app.get("/xxx")
        def handler(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
