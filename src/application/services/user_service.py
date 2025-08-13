"""
用户应用服务
"""
from typing import List, Optional

from src.domain.entities.user_orm import UserORM
from src.domain.repositories.user_repository import UserRepository
from src.domain.services.user_service import UserDomainService

from ..dtos.user_dto import CreateUserDTO, UpdateUserDTO, UserDTO


class UserApplicationService:
    async def fuzzy_search_users(self, keyword: str, min_length: int = 2) -> List[UserDTO]:
        users = await self._user_repository.fuzzy_search(keyword, min_length)
        return [self._to_dto(user) for user in users]
    """用户应用服务"""
    
    def __init__(self, 
                 user_repository: UserRepository,
                 user_domain_service: UserDomainService):
        self._user_repository = user_repository
        self._user_domain_service = user_domain_service
    
    async def create_user(self, create_user_dto: CreateUserDTO) -> UserDTO:
        """创建用户"""
        user = await self._user_domain_service.create_user(
            create_user_dto.name, 
            create_user_dto.email
        )
        return self._to_dto(user)
    
    async def get_user(self, user_id: str) -> Optional[UserDTO]:
        """获取用户"""
        user = await self._user_repository.find_by_id(user_id)
        return self._to_dto(user) if user else None
    
    async def get_all_users(self) -> List[UserDTO]:
        """获取所有用户"""
        users = await self._user_repository.find_all()
        return [self._to_dto(user) for user in users]
    
    async def update_user(self, update_user_dto: UpdateUserDTO) -> Optional[UserDTO]:
        """更新用户"""
        user = await self._user_repository.find_by_id(update_user_dto.id)
        if not user:
            return None
        
        # 验证邮箱唯一性
        if update_user_dto.email and update_user_dto.email != user.email:
            if not await self._user_domain_service.is_email_unique(
                update_user_dto.email, user.id
            ):
                raise ValueError(f"Email {update_user_dto.email} already exists")
        
        user.update_profile(
            name=update_user_dto.name,
            email=update_user_dto.email
        )
        
        updated_user = await self._user_repository.save(user)
        return self._to_dto(updated_user)
    
    async def delete_user(self, user_id: str) -> bool:
        """删除用户"""
        return await self._user_repository.delete(user_id)
    
    def _to_dto(self, user: UserORM) -> UserDTO:
        """转换为DTO"""
        return UserDTO(
            id=user.id,
            name=user.name,
            email=user.email,
            is_active=user.is_active,
            created_at=user.created_at,
            updated_at=user.updated_at
        )
