import os

from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel, create_engine, select
from sqlmodel.ext.asyncio.session import AsyncSession

from ..utils.path_utils import get_database_path

DATABASE_URL = f"sqlite+aiosqlite:///{get_database_path()}"

engine = create_async_engine(DATABASE_URL, echo=True, future=True)
async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def init_db():
    """初始化数据库，包括Officer表"""
    from ...domain.entities.officer import Officer  # 确保Officer表被注册
    from ...domain.entities.user_orm import UserORM  # 确保User表被注册
    
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
