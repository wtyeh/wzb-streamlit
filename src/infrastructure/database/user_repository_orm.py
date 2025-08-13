from typing import List, Optional

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from ...domain.entities.user_orm import UserORM
from ...domain.repositories.user_repository import UserRepository
from .orm import async_session


class UserRepositoryORM(UserRepository):
    async def fuzzy_search(self, keyword: str, min_length: int = 2) -> List[UserORM]:
        if not keyword or len(keyword) < min_length:
            return []
        async with async_session() as session:
            stmt = (
                select(UserORM)
                .where(
                    (UserORM.name.contains(keyword)) | (UserORM.email.contains(keyword))
                )
                .order_by(UserORM.created_at.desc())
            )
            result = await session.exec(stmt)
            return result.all()

    async def save(self, user: UserORM) -> UserORM:
        async with async_session() as session:
            session.add(user)
            await session.commit()
            await session.refresh(user)
        return user

    async def find_by_id(self, id: str) -> Optional[UserORM]:
        async with async_session() as session:
            result = await session.exec(select(UserORM).where(UserORM.id == id))
            return result.first()

    async def find_all(self) -> List[UserORM]:
        async with async_session() as session:
            result = await session.exec(
                select(UserORM).order_by(UserORM.created_at.desc())
            )
            return result.all()

    async def delete(self, id: str) -> bool:
        async with async_session() as session:
            result = await session.exec(select(UserORM).where(UserORM.id == id))
            user = result.first()
            if user:
                await session.delete(user)
                await session.commit()
                return True
            return False

    async def find_by_email(self, email: str) -> Optional[UserORM]:
        async with async_session() as session:
            result = await session.exec(select(UserORM).where(UserORM.email == email))
            return result.first()

    async def find_active_users(self) -> List[UserORM]:
        async with async_session() as session:
            result = await session.exec(
                select(UserORM)
                .where(UserORM.is_active == True)
                .order_by(UserORM.created_at.desc())
            )
            return result.all()
