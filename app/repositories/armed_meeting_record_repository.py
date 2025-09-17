"""
武装会议记录本仓储层
"""

from datetime import date, datetime
from typing import Any, Dict, List, Optional

from sqlalchemy import and_, desc, func

from ..database import get_db_session
from ..models.armed_meeting_record import ArmedMeetingRecord


class ArmedMeetingRecordRepository:
    """武装会议记录本仓储类"""

    def create(self, record_data: Dict[str, Any]) -> ArmedMeetingRecord:
        """创建会议记录"""
        db = get_db_session()
        try:
            record = ArmedMeetingRecord(**record_data)
            db.add(record)
            db.commit()
            db.refresh(record)
            # 使用expunge避免LazyLoading错误
            db.expunge(record)
            return record
        finally:
            db.close()

    def get_by_id(self, record_id: int) -> Optional[ArmedMeetingRecord]:
        """根据ID获取记录"""
        db = get_db_session()
        try:
            record = (
                db.query(ArmedMeetingRecord)
                .filter(ArmedMeetingRecord.id == record_id)
                .first()
            )
            if record:
                db.expunge(record)
            return record
        finally:
            db.close()

    def get_all(self) -> List[ArmedMeetingRecord]:
        """获取所有记录"""
        db = get_db_session()
        try:
            records = (
                db.query(ArmedMeetingRecord)
                .order_by(desc(ArmedMeetingRecord.serial_number))
                .all()
            )
            # 使用expunge_all避免LazyLoading错误
            for record in records:
                db.expunge(record)
            return records
        finally:
            db.close()

    def update(
        self, record_id: int, update_data: Dict[str, Any]
    ) -> Optional[ArmedMeetingRecord]:
        """更新记录"""
        db = get_db_session()
        try:
            record = (
                db.query(ArmedMeetingRecord)
                .filter(ArmedMeetingRecord.id == record_id)
                .first()
            )
            if record:
                for key, value in update_data.items():
                    if hasattr(record, key):
                        setattr(record, key, value)
                db.commit()
                db.refresh(record)
                db.expunge(record)
            return record
        finally:
            db.close()

    def delete(self, record_id: int) -> bool:
        """删除记录"""
        db = get_db_session()
        try:
            record = (
                db.query(ArmedMeetingRecord)
                .filter(ArmedMeetingRecord.id == record_id)
                .first()
            )
            if record:
                db.delete(record)
                db.commit()
                return True
            return False
        finally:
            db.close()

    def search(self, **filters) -> List[ArmedMeetingRecord]:
        """搜索记录"""
        db = get_db_session()
        try:
            query = db.query(ArmedMeetingRecord)

            # 会议名称筛选（模糊搜索）
            if filters.get("meeting_name"):
                query = query.filter(
                    ArmedMeetingRecord.meeting_name.like(f"%{filters['meeting_name']}%")
                )

            # 地点筛选（模糊搜索）
            if filters.get("location"):
                query = query.filter(
                    ArmedMeetingRecord.location.like(f"%{filters['location']}%")
                )

            # 主持人筛选（模糊搜索）
            if filters.get("host"):
                query = query.filter(
                    ArmedMeetingRecord.host.like(f"%{filters['host']}%")
                )

            # 记录人筛选（模糊搜索）
            if filters.get("recorder"):
                query = query.filter(
                    ArmedMeetingRecord.recorder.like(f"%{filters['recorder']}%")
                )

            # 参加人员筛选（模糊搜索）
            if filters.get("participants"):
                query = query.filter(
                    ArmedMeetingRecord.participants.like(f"%{filters['participants']}%")
                )

            # 时间范围筛选
            if filters.get("start_date") and filters.get("end_date"):
                query = query.filter(
                    and_(
                        ArmedMeetingRecord.meeting_datetime >= filters["start_date"],
                        ArmedMeetingRecord.meeting_datetime <= filters["end_date"],
                    )
                )
            elif filters.get("start_date"):
                query = query.filter(
                    ArmedMeetingRecord.meeting_datetime >= filters["start_date"]
                )
            elif filters.get("end_date"):
                query = query.filter(
                    ArmedMeetingRecord.meeting_datetime <= filters["end_date"]
                )

            records = query.order_by(desc(ArmedMeetingRecord.serial_number)).all()

            # 使用expunge_all避免LazyLoading错误
            for record in records:
                db.expunge(record)
            return records
        finally:
            db.close()

    def get_next_serial_number(self) -> int:
        """获取下一个序号"""
        db = get_db_session()
        try:
            max_serial = db.query(func.max(ArmedMeetingRecord.serial_number)).scalar()
            return (max_serial or 0) + 1
        finally:
            db.close()

    def get_records_by_date_range(
        self, start_date: date, end_date: date
    ) -> List[ArmedMeetingRecord]:
        """根据日期范围获取记录"""
        db = get_db_session()
        try:
            start_datetime = datetime.combine(start_date, datetime.min.time())
            end_datetime = datetime.combine(end_date, datetime.max.time())

            records = (
                db.query(ArmedMeetingRecord)
                .filter(
                    and_(
                        ArmedMeetingRecord.meeting_datetime >= start_datetime,
                        ArmedMeetingRecord.meeting_datetime <= end_datetime,
                    )
                )
                .order_by(desc(ArmedMeetingRecord.meeting_datetime))
                .all()
            )

            for record in records:
                db.expunge(record)
            return records
        finally:
            db.close()

    def get_records_by_location(self, location: str) -> List[ArmedMeetingRecord]:
        """根据地点获取记录"""
        db = get_db_session()
        try:
            records = (
                db.query(ArmedMeetingRecord)
                .filter(ArmedMeetingRecord.location.like(f"%{location}%"))
                .order_by(desc(ArmedMeetingRecord.meeting_datetime))
                .all()
            )

            for record in records:
                db.expunge(record)
            return records
        finally:
            db.close()

    def get_records_by_host(self, host: str) -> List[ArmedMeetingRecord]:
        """根据主持人获取记录"""
        db = get_db_session()
        try:
            records = (
                db.query(ArmedMeetingRecord)
                .filter(ArmedMeetingRecord.host.like(f"%{host}%"))
                .order_by(desc(ArmedMeetingRecord.meeting_datetime))
                .all()
            )

            for record in records:
                db.expunge(record)
            return records
        finally:
            db.close()


# 创建全局仓储实例
armed_meeting_record_repository = ArmedMeetingRecordRepository()
