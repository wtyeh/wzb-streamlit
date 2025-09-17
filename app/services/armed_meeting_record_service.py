"""
武装会议记录本服务层
"""

import os
from datetime import date, datetime
from typing import Any, Dict, List, Optional

from ..models.armed_meeting_record import ArmedMeetingRecord
from ..repositories.armed_meeting_record_repository import (
    armed_meeting_record_repository,
)


class ArmedMeetingRecordService:
    """武装会议记录本服务类"""

    def __init__(self):
        self.repository = armed_meeting_record_repository

    def create_record(self, record_data: Dict[str, Any]) -> ArmedMeetingRecord:
        """创建会议记录"""
        # 处理日期时间字段
        if isinstance(record_data.get("meeting_datetime"), str):
            try:
                record_data["meeting_datetime"] = datetime.strptime(
                    record_data["meeting_datetime"], "%Y-%m-%d %H:%M"
                )
            except ValueError:
                try:
                    record_data["meeting_datetime"] = datetime.strptime(
                        record_data["meeting_datetime"], "%Y-%m-%d"
                    )
                except ValueError:
                    record_data["meeting_datetime"] = None

        # 获取下一个序号
        record_data["serial_number"] = self.repository.get_next_serial_number()

        # 创建记录
        return self.repository.create(record_data)

    def get_all_records(self) -> List[ArmedMeetingRecord]:
        """获取所有会议记录"""
        return self.repository.get_all()

    def get_record_by_id(self, record_id: int) -> Optional[ArmedMeetingRecord]:
        """根据ID获取记录"""
        return self.repository.get_by_id(record_id)

    def update_record(
        self, record_id: int, update_data: Dict[str, Any]
    ) -> Optional[ArmedMeetingRecord]:
        """更新记录"""
        # 处理日期时间字段
        if isinstance(update_data.get("meeting_datetime"), str):
            try:
                update_data["meeting_datetime"] = datetime.strptime(
                    update_data["meeting_datetime"], "%Y-%m-%d %H:%M"
                )
            except ValueError:
                try:
                    update_data["meeting_datetime"] = datetime.strptime(
                        update_data["meeting_datetime"], "%Y-%m-%d"
                    )
                except ValueError:
                    update_data["meeting_datetime"] = None

        return self.repository.update(record_id, update_data)

    def delete_record(self, record_id: int) -> bool:
        """删除记录"""
        return self.repository.delete(record_id)

    def search_records(self, **filters) -> List[ArmedMeetingRecord]:
        """搜索记录"""
        query_filters = {}

        # 会议名称筛选
        if filters.get("meeting_name"):
            query_filters["meeting_name"] = filters["meeting_name"]

        # 地点筛选
        if filters.get("location"):
            query_filters["location"] = filters["location"]

        # 主持人筛选
        if filters.get("host"):
            query_filters["host"] = filters["host"]

        # 记录人筛选
        if filters.get("recorder"):
            query_filters["recorder"] = filters["recorder"]

        # 参加人员筛选
        if filters.get("participants"):
            query_filters["participants"] = filters["participants"]

        # 时间范围筛选
        if filters.get("start_date"):
            query_filters["start_date"] = filters["start_date"]

        if filters.get("end_date"):
            query_filters["end_date"] = filters["end_date"]

        return self.repository.search(**query_filters)

    def validate_record_data(self, record_data: Dict[str, Any]) -> tuple[bool, str]:
        """验证记录数据"""
        # 必填字段验证
        required_fields = {
            "meeting_name": "会议名称",
            "meeting_datetime": "日期及时间",
            "location": "地点",
            "participants": "参加人员",
            "host": "主持人",
            "recorder": "记录人",
        }

        for field, field_name in required_fields.items():
            if not record_data.get(field):
                return False, f"{field_name}不能为空"

        # 字段长度验证
        if len(record_data.get("meeting_name", "")) > 200:
            return False, "会议名称长度不能超过200个字符"

        if len(record_data.get("location", "")) > 200:
            return False, "地点长度不能超过200个字符"

        if len(record_data.get("host", "")) > 100:
            return False, "主持人长度不能超过100个字符"

        if len(record_data.get("recorder", "")) > 100:
            return False, "记录人长度不能超过100个字符"

        # 日期时间验证
        if isinstance(record_data.get("meeting_datetime"), str):
            try:
                datetime.strptime(record_data["meeting_datetime"], "%Y-%m-%d %H:%M")
            except ValueError:
                try:
                    datetime.strptime(record_data["meeting_datetime"], "%Y-%m-%d")
                except ValueError:
                    return False, "日期及时间格式不正确"

        return True, ""

    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        all_records = self.get_all_records()

        stats = {
            "total_records": len(all_records),
            "monthly_statistics": {},
            "location_statistics": {},
            "host_statistics": {},
        }

        # 按月统计
        for record in all_records:
            if record.meeting_datetime:
                month_key = record.meeting_datetime.strftime("%Y-%m")
                stats["monthly_statistics"][month_key] = (
                    stats["monthly_statistics"].get(month_key, 0) + 1
                )

        # 按地点统计
        for record in all_records:
            if record.location:
                stats["location_statistics"][record.location] = (
                    stats["location_statistics"].get(record.location, 0) + 1
                )

        # 按主持人统计
        for record in all_records:
            if record.host:
                stats["host_statistics"][record.host] = (
                    stats["host_statistics"].get(record.host, 0) + 1
                )

        return stats

    def export_to_csv(self, records: List[ArmedMeetingRecord]) -> str:
        """导出为CSV格式"""
        import csv
        import io

        output = io.StringIO()
        writer = csv.writer(output)

        # 写入表头
        headers = [
            "序号",
            "会议名称",
            "日期及时间",
            "地点",
            "参加人员",
            "主持人",
            "记录人",
            "主要内容",
            "创建时间",
            "更新时间",
        ]
        writer.writerow(headers)

        # 写入数据
        for record in records:
            writer.writerow(
                [
                    record.serial_number or "",
                    record.meeting_name or "",
                    (
                        record.meeting_datetime.strftime("%Y-%m-%d %H:%M")
                        if record.meeting_datetime
                        else ""
                    ),
                    record.location or "",
                    record.participants or "",
                    record.host or "",
                    record.recorder or "",
                    record.main_content or "",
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
            )

        return output.getvalue()


# 创建全局服务实例
armed_meeting_record_service = ArmedMeetingRecordService()
