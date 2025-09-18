"""
重要事项登记业务逻辑层
"""

import csv
import io
from datetime import datetime
from typing import List, Optional, Tuple

from ..models.important_matter_record import ImportantMatterRecord
from ..repositories.important_matter_record_repository import (
    important_matter_record_repository,
)


class ImportantMatterRecordService:
    """重要事项登记业务逻辑层"""

    def __init__(self):
        self.repository = important_matter_record_repository

    def create_record(self, record_data: dict) -> ImportantMatterRecord:
        """创建重要事项记录"""
        try:
            # 验证数据
            is_valid, error_message = self.validate_record_data(record_data)
            if not is_valid:
                raise ValueError(error_message)

            # 检查时间是否重复
            if self.repository.exists_by_time(
                record_data["year"], record_data["month"], record_data["week"]
            ):
                raise ValueError(
                    f"{record_data['year']}年{record_data['month']}月第{record_data['week']}周的记录已存在"
                )

            return self.repository.create(record_data)
        except Exception as e:
            raise Exception(f"创建重要事项记录失败: {str(e)}")

    def get_record_by_id(self, record_id: int) -> Optional[ImportantMatterRecord]:
        """根据ID获取记录"""
        try:
            return self.repository.get_by_id(record_id)
        except Exception as e:
            raise Exception(f"获取重要事项记录失败: {str(e)}")

    def get_all_records(self) -> List[ImportantMatterRecord]:
        """获取所有记录"""
        try:
            return self.repository.get_all()
        except Exception as e:
            raise Exception(f"获取重要事项记录列表失败: {str(e)}")

    def search_records(
        self,
        year: Optional[int] = None,
        month: Optional[int] = None,
        week: Optional[int] = None,
        superior_inspection: Optional[str] = None,
        important_meeting: Optional[str] = None,
        major_activity: Optional[str] = None,
        training_task: Optional[str] = None,
    ) -> List[ImportantMatterRecord]:
        """搜索记录"""
        try:
            return self.repository.search(
                year=year,
                month=month,
                week=week,
                superior_inspection=superior_inspection,
                important_meeting=important_meeting,
                major_activity=major_activity,
                training_task=training_task,
            )
        except Exception as e:
            raise Exception(f"搜索重要事项记录失败: {str(e)}")

    def update_record(self, record_id: int, update_data: dict) -> bool:
        """更新记录"""
        try:
            # 验证数据
            is_valid, error_message = self.validate_record_data(update_data)
            if not is_valid:
                raise ValueError(error_message)

            # 如果时间有变化，检查新时间是否重复
            if "year" in update_data or "month" in update_data or "week" in update_data:
                current_record = self.repository.get_by_id(record_id)
                if current_record:
                    new_year = update_data.get("year", current_record.year)
                    new_month = update_data.get("month", current_record.month)
                    new_week = update_data.get("week", current_record.week)

                    if self.repository.exists_by_time(
                        new_year, new_month, new_week, exclude_id=record_id
                    ):
                        raise ValueError(
                            f"{new_year}年{new_month}月第{new_week}周的记录已存在"
                        )

            return self.repository.update(record_id, update_data)
        except Exception as e:
            raise Exception(f"更新重要事项记录失败: {str(e)}")

    def delete_record(self, record_id: int) -> bool:
        """删除记录"""
        try:
            return self.repository.delete(record_id)
        except Exception as e:
            raise Exception(f"删除重要事项记录失败: {str(e)}")

    def validate_record_data(self, data: dict) -> Tuple[bool, str]:
        """验证记录数据"""
        try:
            # 检查必填字段
            required_fields = ["year", "month", "week"]
            for field in required_fields:
                if field not in data or data[field] is None:
                    return False, f"{self._get_field_display_name(field)}不能为空"

            # 验证年份
            year = data.get("year")
            if year is not None:
                current_year = datetime.now().year
                if year < 2000 or year > current_year + 10:
                    return False, f"年份必须在2000-{current_year + 10}之间"

            # 验证月份
            month = data.get("month")
            if month is not None:
                if month < 1 or month > 12:
                    return False, "月份必须在1-12之间"

            # 验证周数
            week = data.get("week")
            if week is not None:
                if week < 1 or week > 5:
                    return False, "周数必须在1-5之间"

            return True, ""
        except Exception as e:
            return False, f"数据验证失败: {str(e)}"

    def _get_field_display_name(self, field_name: str) -> str:
        """获取字段显示名称"""
        field_names = {
            "year": "年份",
            "month": "月份",
            "week": "第几周",
            "superior_inspection": "上级检查",
            "important_meeting": "重要会议",
            "major_activity": "大项活动",
            "training_task": "演训任务",
        }
        return field_names.get(field_name, field_name)

    def export_to_csv(
        self, records: List[ImportantMatterRecord], include_details: bool = True
    ) -> str:
        """导出为CSV格式"""
        try:
            output = io.StringIO()
            writer = csv.writer(output)

            # 写入表头
            if include_details:
                headers = [
                    "序号",
                    "年份",
                    "月份",
                    "第几周",
                    "上级检查",
                    "重要会议",
                    "大项活动",
                    "演训任务",
                    "创建时间",
                    "更新时间",
                ]
            else:
                headers = [
                    "序号",
                    "年份",
                    "月份",
                    "第几周",
                    "上级检查",
                    "重要会议",
                    "大项活动",
                    "演训任务",
                ]

            writer.writerow(headers)

            # 写入数据
            for record in records:
                if include_details:
                    row = [
                        record.serial_number,
                        record.year,
                        record.month,
                        record.week,
                        self._clean_html_content(record.superior_inspection) or "",
                        self._clean_html_content(record.important_meeting) or "",
                        self._clean_html_content(record.major_activity) or "",
                        self._clean_html_content(record.training_task) or "",
                        (
                            record.created_at.strftime("%Y-%m-%d %H:%M:%S")
                            if record.created_at
                            else ""
                        ),
                        (
                            record.updated_at.strftime("%Y-%m-%d %H:%M:%S")
                            if record.updated_at
                            else ""
                        ),
                    ]
                else:
                    row = [
                        record.serial_number,
                        record.year,
                        record.month,
                        record.week,
                        self._clean_html_content(record.superior_inspection) or "",
                        self._clean_html_content(record.important_meeting) or "",
                        self._clean_html_content(record.major_activity) or "",
                        self._clean_html_content(record.training_task) or "",
                    ]
                writer.writerow(row)

            return output.getvalue()
        except Exception as e:
            raise Exception(f"导出CSV失败: {str(e)}")

    def _clean_html_content(self, html_content: str) -> str:
        """清理HTML内容"""
        if not html_content:
            return ""

        import re

        # 移除HTML标签
        clean_text = re.sub(r"<[^>]+>", "", html_content)
        # 移除多余的空白字符
        clean_text = re.sub(r"\s+", " ", clean_text).strip()
        return clean_text

    def get_statistics(self) -> dict:
        """获取统计信息"""
        try:
            records = self.get_all_records()

            # 按年份统计
            year_stats = {}
            month_stats = {}

            for record in records:
                # 年份统计
                year = record.year
                if year not in year_stats:
                    year_stats[year] = 0
                year_stats[year] += 1

                # 月份统计
                month_key = f"{record.year}年{record.month}月"
                if month_key not in month_stats:
                    month_stats[month_key] = 0
                month_stats[month_key] += 1

            return {
                "total_count": len(records),
                "year_stats": year_stats,
                "month_stats": month_stats,
                "years": list(year_stats.keys()),
                "latest_year": max(year_stats.keys()) if year_stats else None,
            }
        except Exception as e:
            raise Exception(f"获取统计信息失败: {str(e)}")

    def get_title_by_filter(
        self,
        year: Optional[int] = None,
        month: Optional[int] = None,
        week: Optional[int] = None,
    ) -> str:
        """根据筛选条件生成标题"""
        try:
            if month and week:
                return f"{month}月份第{week}周重要事项登记"
            elif month:
                return f"{month}月份重要事项登记"
            elif year:
                return f"{year}年重要事项登记"
            else:
                return "重要事项登记"
        except Exception as e:
            return "重要事项登记"


# 创建服务实例
important_matter_record_service = ImportantMatterRecordService()
important_matter_record_service = ImportantMatterRecordService()
