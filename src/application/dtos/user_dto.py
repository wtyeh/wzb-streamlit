"""
用户DTO（数据传输对象）
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class UserDTO:
    """用户DTO"""

    id: str
    name: str
    email: str
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None


@dataclass
class CreateUserDTO:
    """创建用户DTO"""

    name: str
    email: str


@dataclass
class UpdateUserDTO:
    """更新用户DTO"""

    id: str
    name: Optional[str] = None
    email: Optional[str] = None
