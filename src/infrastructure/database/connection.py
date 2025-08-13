"""
数据库配置和连接管理 - 使用SQLAlchemy ORM
"""

import os
import uuid
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from sqlalchemy import Column, String
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from ..utils.path_utils import get_database_path

# 创建基类
Base = declarative_base()


class DatabaseManager:
    """数据库管理器"""

    def __init__(self, db_path: str = None):
        self.db_path = db_path or str(get_database_path())
        # 使用异步SQLite引擎
        self.engine = create_async_engine(
            f"sqlite+aiosqlite:///{self.db_path}", echo=False
        )
        self.async_session = sessionmaker(
            self.engine, expire_on_commit=False, class_=AsyncSession
        )

    @asynccontextmanager
    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        """获取数据库会话"""
        async with self.async_session() as session:
            try:
                yield session
            finally:
                await session.close()

    async def initialize_database(self):
        """初始化数据库"""
        # 创建所有表
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)


from datetime import datetime

# 模型定义
from sqlalchemy import Boolean, Column, DateTime, String


class User(Base):
    """用户模型"""

    __tablename__ = "users"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, nullable=False)
    updated_at = Column(DateTime, nullable=True)


# 全局数据库管理器实例
db_manager = DatabaseManager()
