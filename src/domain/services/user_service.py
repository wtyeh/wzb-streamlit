"""
用户领域服务
"""
from typing import Optional

from ..entities.user_orm import UserORM
from ..repositories.user_repository import UserRepository


class UserDomainService:
    """用户领域服务"""
    
    def __init__(self, user_repository: UserRepository):
        self._user_repository = user_repository
    
    async def is_email_unique(self, email: str, exclude_user_id: Optional[str] = None) -> bool:
        """检查邮箱是否唯一"""
        existing_user = await self._user_repository.find_by_email(email)
        if not existing_user:
            return True
        
        if exclude_user_id and existing_user.id == exclude_user_id:
            return True
        
        return False
    
    async def create_user(self, name: str, email: str) -> UserORM:
        """创建用户（业务规则验证）"""
        if not await self.is_email_unique(email):
            raise ValueError(f"Email {email} already exists")
        
        user = UserORM(name=name, email=email)
        return await self._user_repository.save(user)
