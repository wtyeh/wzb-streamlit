"""
重要事项登记数据访问层
"""

from datetime import datetime
from typing import List, Optional

from sqlalchemy import and_, desc, func, or_
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from ..database import get_db_session
from ..models.important_matter_record import ImportantMatterRecord


class ImportantMatterRecordRepository:
    """重要事项登记数据访问层"""

    def __init__(self):
        pass

    def create(self, record_data: dict) -> ImportantMatterRecord:
        """创建重要事项记录"""
        with get_db_session() as session:
            try:
                # 生成序号
                max_serial = session.query(
                    func.max(ImportantMatterRecord.serial_number)
                ).scalar()
                next_serial = (max_serial or 0) + 1

                # 创建记录
                record = ImportantMatterRecord(
                    serial_number=next_serial,
                    year=record_data.get("year"),
                    month=record_data.get("month"),
                    week=record_data.get("week"),
                    superior_inspection=record_data.get("superior_inspection"),
                    important_meeting=record_data.get("important_meeting"),
                    major_activity=record_data.get("major_activity"),
                    training_task=record_data.get("training_task"),
                )

                session.add(record)
                session.commit()
                session.refresh(record)
                return record
            except SQLAlchemyError as e:
                session.rollback()
                raise Exception(f"创建重要事项记录失败: {str(e)}")

    def get_by_id(self, record_id: int) -> Optional[ImportantMatterRecord]:
        """根据ID获取记录"""
        with get_db_session() as session:
            try:
                return (
                    session.query(ImportantMatterRecord)
                    .filter(ImportantMatterRecord.id == record_id)
                    .first()
                )
            except SQLAlchemyError as e:
                raise Exception(f"获取重要事项记录失败: {str(e)}")

    def get_all(self) -> List[ImportantMatterRecord]:
        """获取所有记录"""
        with get_db_session() as session:
            try:
                return (
                    session.query(ImportantMatterRecord)
                    .order_by(
                        desc(ImportantMatterRecord.year),
                        desc(ImportantMatterRecord.month),
                        desc(ImportantMatterRecord.week),
                    )
                    .all()
                )
            except SQLAlchemyError as e:
                raise Exception(f"获取重要事项记录列表失败: {str(e)}")

    def search(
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
        with get_db_session() as session:
            try:
                query = session.query(ImportantMatterRecord)

                # 构建查询条件
                conditions = []

                if year is not None:
                    conditions.append(ImportantMatterRecord.year == year)

                if month is not None:
                    conditions.append(ImportantMatterRecord.month == month)

                if week is not None:
                    conditions.append(ImportantMatterRecord.week == week)

                if superior_inspection:
                    conditions.append(
                        ImportantMatterRecord.superior_inspection.contains(
                            superior_inspection
                        )
                    )

                if important_meeting:
                    conditions.append(
                        ImportantMatterRecord.important_meeting.contains(
                            important_meeting
                        )
                    )

                if major_activity:
                    conditions.append(
                        ImportantMatterRecord.major_activity.contains(major_activity)
                    )

                if training_task:
                    conditions.append(
                        ImportantMatterRecord.training_task.contains(training_task)
                    )

                if conditions:
                    query = query.filter(and_(*conditions))

                return query.order_by(
                    desc(ImportantMatterRecord.year),
                    desc(ImportantMatterRecord.month),
                    desc(ImportantMatterRecord.week),
                ).all()

            except SQLAlchemyError as e:
                raise Exception(f"搜索重要事项记录失败: {str(e)}")

    def update(self, record_id: int, update_data: dict) -> bool:
        """更新记录"""
        with get_db_session() as session:
            try:
                record = (
                    session.query(ImportantMatterRecord)
                    .filter(ImportantMatterRecord.id == record_id)
                    .first()
                )

                if not record:
                    raise Exception("记录不存在")

                # 更新字段
                for key, value in update_data.items():
                    if hasattr(record, key) and key not in [
                        "id",
                        "serial_number",
                        "created_at",
                    ]:
                        setattr(record, key, value)

                record.updated_at = datetime.now()
                session.commit()
                return True

            except SQLAlchemyError as e:
                session.rollback()
                raise Exception(f"更新重要事项记录失败: {str(e)}")

    def delete(self, record_id: int) -> bool:
        """删除记录"""
        with get_db_session() as session:
            try:
                record = (
                    session.query(ImportantMatterRecord)
                    .filter(ImportantMatterRecord.id == record_id)
                    .first()
                )

                if not record:
                    raise Exception("记录不存在")

                session.delete(record)
                session.commit()
                return True

            except SQLAlchemyError as e:
                session.rollback()
                raise Exception(f"删除重要事项记录失败: {str(e)}")

    def count(self) -> int:
        """获取记录总数"""
        with get_db_session() as session:
            try:
                return session.query(ImportantMatterRecord).count()
            except SQLAlchemyError as e:
                raise Exception(f"获取记录总数失败: {str(e)}")

    def exists_by_time(
        self, year: int, month: int, week: int, exclude_id: Optional[int] = None
    ) -> bool:
        """检查指定时间是否已存在记录"""
        with get_db_session() as session:
            try:
                query = session.query(ImportantMatterRecord).filter(
                    and_(
                        ImportantMatterRecord.year == year,
                        ImportantMatterRecord.month == month,
                        ImportantMatterRecord.week == week,
                    )
                )

                if exclude_id:
                    query = query.filter(ImportantMatterRecord.id != exclude_id)

                return query.first() is not None
            except SQLAlchemyError as e:
                raise Exception(f"检查记录是否存在失败: {str(e)}")


# 创建仓库实例
important_matter_record_repository = ImportantMatterRecordRepository()
