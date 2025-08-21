from typing import List, Optional

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from ...domain.entities.officer import Officer
from .orm import async_session


class OfficerRepository:
    """专武干部仓库"""
    
    def __init__(self):
        pass

    async def _get_session(self) -> AsyncSession:
        """获取异步会话"""
        return async_session()

    async def get_all(self) -> List[Officer]:
        """获取所有专武干部"""
        async with await self._get_session() as session:
            result = await session.exec(select(Officer))
            return result.all()

    async def add(self, officer: Officer) -> Officer:
        """添加专武干部"""
        async with await self._get_session() as session:
            session.add(officer)
            await session.commit()
            await session.refresh(officer)
            return officer

    async def update(self, officer: Officer) -> Officer:
        """更新专武干部"""
        async with await self._get_session() as session:
            # 获取现有记录
            existing = await session.get(Officer, officer.id)
            if existing:
                # 更新字段
                for key, value in officer.dict(exclude_unset=True).items():
                    if key != "id":
                        setattr(existing, key, value)
                await session.commit()
                await session.refresh(existing)
                return existing
            else:
                # 如果不存在则添加
                session.add(officer)
                await session.commit()
                await session.refresh(officer)
                return officer

    async def delete(self, officer_id: int) -> bool:
        """删除专武干部"""
        async with await self._get_session() as session:
            officer = await session.get(Officer, officer_id)
            if officer:
                await session.delete(officer)
                await session.commit()
                return True
            return False

    async def get_by_id(self, officer_id: int) -> Optional[Officer]:
        """根据ID获取专武干部"""
        async with await self._get_session() as session:
            return await session.get(Officer, officer_id)
