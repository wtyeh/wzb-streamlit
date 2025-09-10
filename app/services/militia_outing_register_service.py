"""
民兵外出登记本服务层
"""

import os
from datetime import date, datetime
from typing import Any, Dict, List, Optional

from ..models.militia_outing_register import MilitiaOutingRegister
from ..repositories.militia_outing_register_repository import (
    militia_outing_register_repository,
)


class MilitiaOutingRegisterService:
    """民兵外出登记本服务类"""

    def __init__(self):
        self.repository = militia_outing_register_repository

    def get_register_by_id(self, register_id: int) -> Optional[MilitiaOutingRegister]:
        """根据ID获取登记记录"""
        return self.repository.get_register_by_id(register_id)

    def get_all_registers(self) -> List[MilitiaOutingRegister]:
        """获取所有登记记录"""
        return self.repository.get_all_registers()

    def get_registers_by_filters(
        self,
        name_keyword: Optional[str] = None,
        outing_start_date: Optional[date] = None,
        outing_end_date: Optional[date] = None,
        return_start_date: Optional[date] = None,
        return_end_date: Optional[date] = None,
    ) -> List[MilitiaOutingRegister]:
        """根据筛选条件获取登记记录"""
        return self.repository.get_registers_by_filters(
            name_keyword=name_keyword,
            outing_start_date=outing_start_date,
            outing_end_date=outing_end_date,
            return_start_date=return_start_date,
            return_end_date=return_end_date,
        )

    def create_register(
        self, register_data: Dict[str, Any]
    ) -> Optional[MilitiaOutingRegister]:
        """创建登记记录"""
        # 处理日期字段
        processed_data = self._process_date_fields(register_data)
        return self.repository.create_register(processed_data)

    def update_register(
        self, register_id: int, register_data: Dict[str, Any]
    ) -> Optional[MilitiaOutingRegister]:
        """更新登记记录"""
        # 处理日期字段
        processed_data = self._process_date_fields(register_data)
        return self.repository.update_register(register_id, processed_data)

    def delete_register(self, register_id: int) -> bool:
        """删除登记记录"""
        return self.repository.delete_register(register_id)

    def batch_delete_registers(self, register_ids: List[int]) -> int:
        """批量删除登记记录"""
        return self.repository.batch_delete_registers(register_ids)

    def get_available_years(self) -> List[int]:
        """获取可用的年度列表"""
        years = self.repository.get_available_years()
        if not years:
            # 如果没有数据，返回当前年度
            years = [datetime.now().year]
        return years

    def get_available_units(self) -> List[str]:
        """获取可用的单位列表"""
        return self.repository.get_available_units()

    def get_statistics(
        self, year: Optional[int] = None, unit: Optional[str] = None
    ) -> Dict[str, Any]:
        """获取统计信息"""
        return self.repository.get_statistics(year, unit)

    def _process_date_fields(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """处理日期字段，确保格式正确"""
        processed_data = data.copy()

        date_fields = ["outing_date", "planned_return_date", "actual_return_date"]

        for field in date_fields:
            if field in processed_data and processed_data[field]:
                value = processed_data[field]
                if isinstance(value, str):
                    try:
                        # 尝试解析字符串日期
                        processed_data[field] = datetime.strptime(
                            value, "%Y-%m-%d"
                        ).date()
                    except ValueError:
                        # 如果解析失败，设置为None
                        processed_data[field] = None
                elif isinstance(value, datetime):
                    processed_data[field] = value.date()
                elif not isinstance(value, date):
                    processed_data[field] = None

        return processed_data


# 创建全局实例
militia_outing_register_service = MilitiaOutingRegisterService()
