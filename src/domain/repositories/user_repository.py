"""
用户仓储接口
"""
from abc import abstractmethod
from typing import List, Optional

from ..entities.user_orm import UserORM
from .base import Repository


class UserRepository(Repository[UserORM]):
    """用户仓储接口"""
    
    @abstractmethod
    async def find_by_email(self, email: str) -> Optional[UserORM]:
        """根据邮箱查找用户"""
        pass
    
    @abstractmethod
    async def find_active_users(self) -> List[UserORM]:
        """查找活跃用户"""
        pass
