"""
民兵军事训练统计表服务层
"""

from datetime import datetime
from typing import Any, Dict, List, Optional

from ..models.militia_training_record import MilitiaTrainingRecord
from ..repositories.militia_training_record_repository import (
    MilitiaTrainingRecordRepository,
)


class MilitiaTrainingRecordService:
    """民兵军事训练统计表服务类"""

    def __init__(self):
        self.repository = MilitiaTrainingRecordRepository()

    def create_record(self, record_data: Dict[str, Any]) -> MilitiaTrainingRecord:
        """创建记录"""
        return self.repository.create(record_data)

    def get_record_by_id(self, record_id: int) -> Optional[MilitiaTrainingRecord]:
        """根据ID获取记录"""
        return self.repository.get_by_id(record_id)

    def get_all_records(self) -> List[MilitiaTrainingRecord]:
        """获取所有记录"""
        return self.repository.get_all()

    def update_record(self, record_id: int, record_data: Dict[str, Any]) -> bool:
        """更新记录"""
        return self.repository.update(record_id, record_data)

    def delete_record(self, record_id: int) -> bool:
        """删除记录"""
        return self.repository.delete(record_id)

    def delete_multiple_records(self, record_ids: List[int]) -> int:
        """批量删除记录"""
        return self.repository.delete_multiple(record_ids)

    def search_records(self, criteria: Dict[str, Any]) -> List[MilitiaTrainingRecord]:
        """搜索记录"""
        return self.repository.search(criteria)


militia_training_record_service = MilitiaTrainingRecordService()
