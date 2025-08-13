"""
仓储基类接口
"""
from abc import ABC, abstractmethod
from typing import List, Optional, TypeVar, Generic

T = TypeVar('T')


class Repository(ABC, Generic[T]):
    """仓储基类"""
    
    @abstractmethod
    async def save(self, entity: T) -> T:
        """保存实体"""
        pass
    
    @abstractmethod
    async def find_by_id(self, id: str) -> Optional[T]:
        """根据ID查找实体"""
        pass
    
    @abstractmethod
    async def find_all(self) -> List[T]:
        """查找所有实体"""
        pass
    
    @abstractmethod
    async def delete(self, id: str) -> bool:
        """删除实体"""
        pass
