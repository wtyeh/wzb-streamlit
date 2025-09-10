"""
民兵要事登记本服务层
"""

from datetime import date, datetime
from typing import List, Optional

from ..database import get_db_context
from ..models.militia_important_matter import MilitiaImportantMatter
from ..repositories.militia_important_matter_repository import (
    militia_important_matter_repository,
)


class MilitiaImportantMatterService:
    """民兵要事登记本服务类"""

    def __init__(self):
        self.repository = militia_important_matter_repository

    def get_all_matters(self) -> List[MilitiaImportantMatter]:
        """获取所有要事登记记录"""
        with get_db_context() as session:
            return self.repository.get_all(session)

    def get_matter_by_id(self, matter_id: int) -> Optional[MilitiaImportantMatter]:
        """根据ID获取要事登记记录"""
        with get_db_context() as session:
            matter = self.repository.get_by_id(session, matter_id)
            if matter:
                # 将对象从session中分离，使其可以在session关闭后使用
                session.expunge(matter)
            return matter

    def get_matters_by_filters(
        self, year: Optional[int] = None, unit: Optional[str] = None
    ) -> List[MilitiaImportantMatter]:
        """根据筛选条件获取要事登记记录"""
        with get_db_context() as session:
            matters = self.repository.get_by_filters(session, year, unit)
            # 将对象从session中分离，使其可以在session关闭后使用
            for matter in matters:
                session.expunge(matter)
            return matters

    def create_matter(self, matter_data: dict) -> MilitiaImportantMatter:
        """创建新的要事登记记录"""
        with get_db_context() as session:
            # 数据验证和处理
            processed_data = self._process_matter_data(matter_data)
            return self.repository.create(session, processed_data)

    def update_matter(
        self, matter_id: int, matter_data: dict
    ) -> Optional[MilitiaImportantMatter]:
        """更新要事登记记录"""
        with get_db_context() as session:
            # 数据验证和处理
            processed_data = self._process_matter_data(matter_data)
            return self.repository.update(session, matter_id, processed_data)

    def delete_matter(self, matter_id: int) -> bool:
        """删除要事登记记录"""
        with get_db_context() as session:
            return self.repository.delete(session, matter_id)

    def get_available_years(self) -> List[int]:
        """获取可用的年份列表"""
        with get_db_context() as session:
            return self.repository.get_available_years(session)

    def get_available_units(self) -> List[str]:
        """获取可用的单位列表"""
        with get_db_context() as session:
            return self.repository.get_available_units(session)

    def search_matters(
        self,
        keyword: str,
        year: Optional[int] = None,
        unit: Optional[str] = None,
    ) -> List[MilitiaImportantMatter]:
        """搜索要事登记记录"""
        with get_db_context() as session:
            return self.repository.search(session, keyword, year, unit)

    def get_matters_count(self) -> int:
        """获取要事登记记录总数"""
        with get_db_context() as session:
            return self.repository.get_count(session)

    def get_statistics(self, year: Optional[int] = None) -> dict:
        """获取要事登记统计信息"""
        with get_db_context() as session:
            return self.repository.get_statistics(session, year)

    def _process_matter_data(self, matter_data: dict) -> dict:
        """处理要事登记数据"""
        processed_data = matter_data.copy()

        # 处理日期字段
        if "record_date" in processed_data and isinstance(
            processed_data["record_date"], date
        ):
            # 确保日期格式正确
            pass

        # 处理整数字段
        int_fields = [
            "planned_officers",
            "planned_militia",
            "planned_total",
            "actual_officers",
            "actual_militia",
            "actual_total",
            "morning_9_planned",
            "morning_9_actual",
            "morning_10_planned",
            "morning_10_actual",
            "morning_11_planned",
            "morning_11_actual",
            "afternoon_13_planned",
            "afternoon_13_actual",
            "afternoon_14_planned",
            "afternoon_14_actual",
            "afternoon_15_planned",
            "afternoon_15_actual",
            "evening_19_planned",
            "evening_19_actual",
            "evening_20_planned",
            "evening_20_actual",
        ]

        for field in int_fields:
            if field in processed_data:
                try:
                    value = processed_data[field]
                    if value is None or value == "":
                        processed_data[field] = 0
                    else:
                        processed_data[field] = int(value)
                except (ValueError, TypeError):
                    processed_data[field] = 0

        # 处理字符串字段，确保不为None
        string_fields = [
            "event",
            "unit",
            "weekday",
            "weather",
            "duty_officer",
            "leader_signature",
            "morning_9_content",
            "morning_9_location",
            "morning_9_rate",
            "morning_10_content",
            "morning_10_location",
            "morning_10_rate",
            "morning_11_content",
            "morning_11_location",
            "morning_11_rate",
            "afternoon_13_content",
            "afternoon_13_location",
            "afternoon_13_rate",
            "afternoon_14_content",
            "afternoon_14_location",
            "afternoon_14_rate",
            "afternoon_15_content",
            "afternoon_15_location",
            "afternoon_15_rate",
            "evening_19_content",
            "evening_19_location",
            "evening_19_rate",
            "evening_20_content",
            "evening_20_location",
            "evening_20_rate",
            "attendance_rate",
        ]

        for field in string_fields:
            if field in processed_data:
                value = processed_data[field]
                if value is None:
                    processed_data[field] = ""
                else:
                    processed_data[field] = str(value).strip()

        # 处理富文本字段
        text_fields = [
            "weapon_equipment",
            "ammunition_fuel",
            "work_evaluation",
            "other_matters",
        ]
        for field in text_fields:
            if field in processed_data:
                value = processed_data[field]
                if value is None:
                    processed_data[field] = ""
                else:
                    processed_data[field] = str(value)

        return processed_data

    def validate_matter_data(self, matter_data: dict) -> tuple[bool, str]:
        """验证要事登记数据"""
        # 必填字段验证
        required_fields = ["record_date", "unit", "event"]

        for field in required_fields:
            if field not in matter_data or not matter_data[field]:
                field_names = {"record_date": "年月日", "unit": "单位", "event": "事件"}
                return False, f"{field_names.get(field, field)}不能为空"

        # 日期验证
        if "record_date" in matter_data:
            try:
                if isinstance(matter_data["record_date"], str):
                    datetime.strptime(matter_data["record_date"], "%Y-%m-%d")
            except ValueError:
                return False, "日期格式不正确"

        # 数字字段验证
        int_fields = [
            "planned_officers",
            "planned_militia",
            "planned_total",
            "actual_officers",
            "actual_militia",
            "actual_total",
        ]

        for field in int_fields:
            if field in matter_data and matter_data[field] is not None:
                try:
                    value = int(matter_data[field])
                    if value < 0:
                        return False, f"{field}不能为负数"
                except (ValueError, TypeError):
                    return False, f"{field}必须为数字"

        return True, ""

    def calculate_attendance_rate(self, planned: int, actual: int) -> str:
        """计算到位率"""
        if planned <= 0:
            return "0%"

        rate = (actual / planned) * 100
        return f"{rate:.1f}%" if rate != int(rate) else f"{int(rate)}%"

    def auto_calculate_totals(self, matter_data: dict) -> dict:
        """自动计算合计数"""
        processed_data = matter_data.copy()

        # 计算应参加合计
        planned_officers = processed_data.get("planned_officers", 0) or 0
        planned_militia = processed_data.get("planned_militia", 0) or 0
        processed_data["planned_total"] = planned_officers + planned_militia

        # 计算实际参加合计
        actual_officers = processed_data.get("actual_officers", 0) or 0
        actual_militia = processed_data.get("actual_militia", 0) or 0
        processed_data["actual_total"] = actual_officers + actual_militia

        # 计算总到位率
        planned_total = processed_data["planned_total"]
        actual_total = processed_data["actual_total"]
        processed_data["attendance_rate"] = self.calculate_attendance_rate(
            planned_total, actual_total
        )

        # 计算各时段到课率
        time_slots = [
            ("morning_9", "上午9:00"),
            ("morning_10", "上午10:00"),
            ("morning_11", "上午11:00"),
            ("afternoon_13", "下午13:00"),
            ("afternoon_14", "下午14:00"),
            ("afternoon_15", "下午15:00"),
            ("evening_19", "晚上19:00"),
            ("evening_20", "晚上20:00"),
        ]

        for slot_key, _ in time_slots:
            planned_key = f"{slot_key}_planned"
            actual_key = f"{slot_key}_actual"
            rate_key = f"{slot_key}_rate"

            planned = processed_data.get(planned_key, 0) or 0
            actual = processed_data.get(actual_key, 0) or 0
            processed_data[rate_key] = self.calculate_attendance_rate(planned, actual)

        return processed_data


# 创建全局服务实例
militia_important_matter_service = MilitiaImportantMatterService()
# 创建全局服务实例
militia_important_matter_service = MilitiaImportantMatterService()
