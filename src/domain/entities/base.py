"""
领域实体基类
"""

import uuid
from abc import ABC
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Entity(ABC):
    """实体基类"""

    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: Optional[datetime] = field(default=None)

    def update_timestamp(self):
        """更新时间戳"""
        self.updated_at = datetime.now()
