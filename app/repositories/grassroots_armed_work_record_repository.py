"""
基层武装工作要事志仓储类
"""

from typing import Any, Dict, List, Optional

from sqlalchemy import and_, asc, desc
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.grassroots_armed_work_record import GrassrootsArmedWorkRecord


class GrassrootsArmedWorkRecordRepository:
    """基层武装工作要事志仓储类"""

    def __init__(self, db: Session = None):
        self.db = db or next(get_db())

    def find_all(self) -> List[GrassrootsArmedWorkRecord]:
        """查找所有记录"""
        return (
            self.db.query(GrassrootsArmedWorkRecord)
            .order_by(
                desc(GrassrootsArmedWorkRecord.year),
                desc(GrassrootsArmedWorkRecord.month),
                desc(GrassrootsArmedWorkRecord.week),
            )
            .all()
        )

    def find_by_id(self, record_id: int) -> Optional[GrassrootsArmedWorkRecord]:
        """根据ID查找记录"""
        return (
            self.db.query(GrassrootsArmedWorkRecord)
            .filter(GrassrootsArmedWorkRecord.id == record_id)
            .first()
        )

    def find_by_year_month_week(
        self, year: int, month: int, week: int
    ) -> Optional[GrassrootsArmedWorkRecord]:
        """根据年月周查找记录"""
        return (
            self.db.query(GrassrootsArmedWorkRecord)
            .filter(
                and_(
                    GrassrootsArmedWorkRecord.year == year,
                    GrassrootsArmedWorkRecord.month == month,
                    GrassrootsArmedWorkRecord.week == week,
                )
            )
            .first()
        )

    def find_by_year(self, year: int) -> List[GrassrootsArmedWorkRecord]:
        """根据年份查找记录"""
        return (
            self.db.query(GrassrootsArmedWorkRecord)
            .filter(GrassrootsArmedWorkRecord.year == year)
            .order_by(
                desc(GrassrootsArmedWorkRecord.month),
                desc(GrassrootsArmedWorkRecord.week),
            )
            .all()
        )

    def find_by_year_month(
        self, year: int, month: int
    ) -> List[GrassrootsArmedWorkRecord]:
        """根据年月查找记录"""
        return (
            self.db.query(GrassrootsArmedWorkRecord)
            .filter(
                and_(
                    GrassrootsArmedWorkRecord.year == year,
                    GrassrootsArmedWorkRecord.month == month,
                )
            )
            .order_by(desc(GrassrootsArmedWorkRecord.week))
            .all()
        )

    def find_by_reporter(self, reporter: str) -> List[GrassrootsArmedWorkRecord]:
        """根据填报人查找记录"""
        return (
            self.db.query(GrassrootsArmedWorkRecord)
            .filter(GrassrootsArmedWorkRecord.reporter.like(f"%{reporter}%"))
            .order_by(
                desc(GrassrootsArmedWorkRecord.year),
                desc(GrassrootsArmedWorkRecord.month),
                desc(GrassrootsArmedWorkRecord.week),
            )
            .all()
        )

    def find_with_filters(
        self,
        year: Optional[int] = None,
        month: Optional[int] = None,
        week: Optional[int] = None,
        reporter: Optional[str] = None,
    ) -> List[GrassrootsArmedWorkRecord]:
        """根据多个条件查找记录"""
        query = self.db.query(GrassrootsArmedWorkRecord)

        if year is not None:
            query = query.filter(GrassrootsArmedWorkRecord.year == year)

        if month is not None:
            query = query.filter(GrassrootsArmedWorkRecord.month == month)

        if week is not None:
            query = query.filter(GrassrootsArmedWorkRecord.week == week)

        if reporter and reporter.strip():
            query = query.filter(
                GrassrootsArmedWorkRecord.reporter.like(f"%{reporter.strip()}%")
            )

        return query.order_by(
            desc(GrassrootsArmedWorkRecord.year),
            desc(GrassrootsArmedWorkRecord.month),
            desc(GrassrootsArmedWorkRecord.week),
        ).all()

    def save(self, record: GrassrootsArmedWorkRecord) -> GrassrootsArmedWorkRecord:
        """保存记录"""
        self.db.add(record)
        self.db.commit()
        self.db.refresh(record)
        return record

    def delete(self, record: GrassrootsArmedWorkRecord) -> bool:
        """删除记录"""
        try:
            self.db.delete(record)
            self.db.commit()
            return True
        except Exception:
            self.db.rollback()
            return False

    def delete_by_id(self, record_id: int) -> bool:
        """根据ID删除记录"""
        record = self.find_by_id(record_id)
        if record:
            return self.delete(record)
        return False

    def exists_by_year_month_week(self, year: int, month: int, week: int) -> bool:
        """检查指定年月周的记录是否存在"""
        return self.find_by_year_month_week(year, month, week) is not None

    def count_all(self) -> int:
        """统计总记录数"""
        return self.db.query(GrassrootsArmedWorkRecord).count()

    def count_by_year(self, year: int) -> int:
        """统计指定年份的记录数"""
        return (
            self.db.query(GrassrootsArmedWorkRecord)
            .filter(GrassrootsArmedWorkRecord.year == year)
            .count()
        )

    def count_by_year_month(self, year: int, month: int) -> int:
        """统计指定年月的记录数"""
        return (
            self.db.query(GrassrootsArmedWorkRecord)
            .filter(
                and_(
                    GrassrootsArmedWorkRecord.year == year,
                    GrassrootsArmedWorkRecord.month == month,
                )
            )
            .count()
        )

    def get_max_serial_number(self) -> int:
        """获取最大序号"""
        result = (
            self.db.query(GrassrootsArmedWorkRecord.serial_number)
            .order_by(desc(GrassrootsArmedWorkRecord.serial_number))
            .first()
        )
        return result[0] if result else 0

    def get_distinct_years(self) -> List[int]:
        """获取所有不重复的年份"""
        years = (
            self.db.query(GrassrootsArmedWorkRecord.year)
            .distinct()
            .order_by(desc(GrassrootsArmedWorkRecord.year))
            .all()
        )
        return [year[0] for year in years]

    def get_distinct_months_by_year(self, year: int) -> List[int]:
        """获取指定年份的所有不重复月份"""
        months = (
            self.db.query(GrassrootsArmedWorkRecord.month)
            .filter(GrassrootsArmedWorkRecord.year == year)
            .distinct()
            .order_by(asc(GrassrootsArmedWorkRecord.month))
            .all()
        )
        return [month[0] for month in months]

    def get_distinct_weeks_by_year_month(self, year: int, month: int) -> List[int]:
        """获取指定年月的所有不重复周数"""
        weeks = (
            self.db.query(GrassrootsArmedWorkRecord.week)
            .filter(
                and_(
                    GrassrootsArmedWorkRecord.year == year,
                    GrassrootsArmedWorkRecord.month == month,
                )
            )
            .distinct()
            .order_by(asc(GrassrootsArmedWorkRecord.week))
            .all()
        )
        return [week[0] for week in weeks]

    def get_distinct_reporters(self) -> List[str]:
        """获取所有不重复的填报人"""
        reporters = (
            self.db.query(GrassrootsArmedWorkRecord.reporter)
            .filter(GrassrootsArmedWorkRecord.reporter.isnot(None))
            .filter(GrassrootsArmedWorkRecord.reporter != "")
            .distinct()
            .order_by(asc(GrassrootsArmedWorkRecord.reporter))
            .all()
        )
        return [reporter[0] for reporter in reporters if reporter[0]]


# 创建仓储实例
grassroots_armed_work_record_repository = GrassrootsArmedWorkRecordRepository()
grassroots_armed_work_record_repository = GrassrootsArmedWorkRecordRepository()
