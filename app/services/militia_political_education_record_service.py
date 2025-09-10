"""
民兵政治教育记录本服务类
"""

from datetime import date
from typing import List, Optional

from ..models.militia_political_education_record import MilitiaPoliticalEducationRecord
from ..repositories.militia_political_education_record_repository import (
    militia_political_education_record_repository,
)


class MilitiaPoliticalEducationRecordService:
    """民兵政治教育记录本服务类"""

    def __init__(self):
        self.repository = militia_political_education_record_repository

    def create_record(self, record_data: dict) -> bool:
        """创建记录"""
        try:
            record = self.repository.create_record(record_data)
            return record is not None
        except Exception as e:
            print(f"创建记录服务失败: {e}")
            return False

    def get_record_by_id(
        self, record_id: int
    ) -> Optional[MilitiaPoliticalEducationRecord]:
        """根据ID获取记录"""
        return self.repository.get_record_by_id(record_id)

    def get_all_records(self) -> List[MilitiaPoliticalEducationRecord]:
        """获取所有记录"""
        return self.repository.get_all_records()

    def get_records_by_filters(
        self,
        lesson_name_keyword: Optional[str] = None,
        instructor_keyword: Optional[str] = None,
        lesson_date_start: Optional[date] = None,
        lesson_date_end: Optional[date] = None,
    ) -> List[MilitiaPoliticalEducationRecord]:
        """根据筛选条件获取记录"""
        return self.repository.get_records_by_filters(
            lesson_name_keyword, instructor_keyword, lesson_date_start, lesson_date_end
        )

    def update_record(self, record_id: int, update_data: dict) -> bool:
        """更新记录"""
        try:
            record = self.repository.update_record(record_id, update_data)
            return record is not None
        except Exception as e:
            print(f"更新记录服务失败: {e}")
            return False

    def delete_record(self, record_id: int) -> bool:
        """删除记录"""
        return self.repository.delete_record(record_id)

    def delete_multiple_records(self, record_ids: List[int]) -> int:
        """批量删除记录"""
        return self.repository.delete_multiple_records(record_ids)

    def get_instructors(self) -> List[str]:
        """获取所有授课人"""
        return self.repository.get_instructors()

    def get_participating_units(self) -> List[str]:
        """获取所有参加单位"""
        return self.repository.get_participating_units()


# 创建全局服务实例
militia_political_education_record_service = MilitiaPoliticalEducationRecordService()
