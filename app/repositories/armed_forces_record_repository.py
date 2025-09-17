"""
武装要事记录本数据访问层
"""

from datetime import datetime
from typing import List, Optional

from sqlalchemy import and_, desc, or_
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.armed_forces_record import ArmedForcesRecord


class ArmedForcesRecordRepository:
    """武装要事记录本数据访问类"""

    def __init__(self):
        self.db: Session = next(get_db())

    def create(self, record_data: dict) -> ArmedForcesRecord:
        """创建武装要事记录"""
        record = ArmedForcesRecord(**record_data)
        self.db.add(record)
        self.db.commit()
        self.db.refresh(record)
        return record

    def get_by_id(self, record_id: int) -> Optional[ArmedForcesRecord]:
        """根据ID获取武装要事记录"""
        return (
            self.db.query(ArmedForcesRecord)
            .filter(ArmedForcesRecord.id == record_id)
            .first()
        )

    def get_all(self) -> List[ArmedForcesRecord]:
        """获取所有武装要事记录"""
        return (
            self.db.query(ArmedForcesRecord)
            .order_by(desc(ArmedForcesRecord.occurrence_time))
            .all()
        )

    def update(self, record_id: int, record_data: dict) -> Optional[ArmedForcesRecord]:
        """更新武装要事记录"""
        record = self.get_by_id(record_id)
        if record:
            for key, value in record_data.items():
                if hasattr(record, key):
                    setattr(record, key, value)
            record.updated_at = datetime.now()
            self.db.commit()
            self.db.refresh(record)
        return record

    def delete(self, record_id: int) -> bool:
        """删除武装要事记录"""
        record = self.get_by_id(record_id)
        if record:
            self.db.delete(record)
            self.db.commit()
            return True
        return False

    def search(
        self,
        name: Optional[str] = None,
        location: Optional[str] = None,
        personnel: Optional[str] = None,
        equipment_used: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
    ) -> List[ArmedForcesRecord]:
        """搜索武装要事记录"""
        query = self.db.query(ArmedForcesRecord)

        # 构建筛选条件
        conditions = []

        if name:
            conditions.append(ArmedForcesRecord.name.like(f"%{name}%"))

        if location:
            conditions.append(ArmedForcesRecord.location.like(f"%{location}%"))

        if personnel:
            conditions.append(ArmedForcesRecord.personnel.like(f"%{personnel}%"))

        if equipment_used:
            conditions.append(
                ArmedForcesRecord.equipment_used.like(f"%{equipment_used}%")
            )

        if start_date:
            conditions.append(ArmedForcesRecord.occurrence_time >= start_date)

        if end_date:
            conditions.append(ArmedForcesRecord.occurrence_time <= end_date)

        if conditions:
            query = query.filter(and_(*conditions))

        # 按发生时间降序排列
        query = query.order_by(desc(ArmedForcesRecord.occurrence_time))

        # 分页
        if offset is not None:
            query = query.offset(offset)
        if limit is not None:
            query = query.limit(limit)

        return query.all()

    def get_statistics(self) -> dict:
        """获取统计信息"""
        total_records = self.db.query(ArmedForcesRecord).count()

        # 按月份统计
        monthly_stats = {}
        records = self.get_all()

        for record in records:
            if record.occurrence_time:
                month_key = record.occurrence_time.strftime("%Y-%m")
                monthly_stats[month_key] = monthly_stats.get(month_key, 0) + 1

        # 按地点统计
        location_stats = {}
        for record in records:
            if record.location:
                location_stats[record.location] = (
                    location_stats.get(record.location, 0) + 1
                )

        return {
            "total_records": total_records,
            "monthly_statistics": monthly_stats,
            "location_statistics": location_stats,
        }

    def get_next_serial_number(self) -> int:
        """获取下一个序号"""
        max_serial = (
            self.db.query(ArmedForcesRecord.serial_number)
            .order_by(desc(ArmedForcesRecord.serial_number))
            .first()
        )
        return (max_serial[0] if max_serial and max_serial[0] else 0) + 1


# 创建全局实例
armed_forces_record_repository = ArmedForcesRecordRepository()
armed_forces_record_repository = ArmedForcesRecordRepository()
