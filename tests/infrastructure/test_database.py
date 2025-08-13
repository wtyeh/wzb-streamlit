"""
数据库连接测试
"""
import asyncio
import os
import tempfile
from pathlib import Path

import pytest
import pytest_asyncio

from src.infrastructure.database.connection import DatabaseManager


@pytest.fixture
def temp_db_path():
    """临时数据库路径"""
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
        db_path = f.name
    yield db_path
    # 清理
    if os.path.exists(db_path):
        os.unlink(db_path)


@pytest_asyncio.fixture
async def db_manager(temp_db_path):
    """数据库管理器实例"""
    manager = DatabaseManager(temp_db_path)
    await manager.initialize_database()
    return manager


class TestDatabaseManager:
    """数据库管理器测试类"""
    
    @pytest.mark.asyncio
    async def test_initialize_database(self, temp_db_path):
        """测试初始化数据库"""
        manager = DatabaseManager(temp_db_path)
        await manager.initialize_database()
        
        # 验证数据库文件存在
        assert os.path.exists(temp_db_path)
        
        # 验证表结构
        async with manager.get_connection() as conn:
            cursor = await conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='users'"
            )
            result = await cursor.fetchone()
            assert result is not None
            assert result['name'] == 'users'
    
    @pytest.mark.asyncio
    async def test_get_connection(self, db_manager):
        """测试获取数据库连接"""
        async with db_manager.get_connection() as conn:
            cursor = await conn.execute("SELECT 1")
            result = await cursor.fetchone()
            assert result[0] == 1
