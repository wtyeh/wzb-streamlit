"""
基层武装工作要事志服务类
"""

from datetime import datetime
from typing import Any, Dict, List, Optional

from sqlalchemy import and_, asc, desc, or_
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.grassroots_armed_work_record import GrassrootsArmedWorkRecord


class GrassrootsArmedWorkRecordService:
    """基层武装工作要事志服务类"""

    def __init__(self):
        self.db: Session = next(get_db())

    def get_all_records(self) -> List[GrassrootsArmedWorkRecord]:
        """获取所有记录"""
        return (
            self.db.query(GrassrootsArmedWorkRecord)
            .order_by(
                desc(GrassrootsArmedWorkRecord.year),
                desc(GrassrootsArmedWorkRecord.month),
                desc(GrassrootsArmedWorkRecord.week),
            )
            .all()
        )

    def get_record_by_id(self, record_id: int) -> Optional[GrassrootsArmedWorkRecord]:
        """根据ID获取记录"""
        return (
            self.db.query(GrassrootsArmedWorkRecord)
            .filter(GrassrootsArmedWorkRecord.id == record_id)
            .first()
        )

    def search_records(
        self,
        year: Optional[int] = None,
        month: Optional[int] = None,
        week: Optional[int] = None,
        reporter: Optional[str] = None,
        **kwargs,
    ) -> List[GrassrootsArmedWorkRecord]:
        """搜索记录"""
        query = self.db.query(GrassrootsArmedWorkRecord)

        conditions = []

        if year is not None:
            conditions.append(GrassrootsArmedWorkRecord.year == year)

        if month is not None:
            conditions.append(GrassrootsArmedWorkRecord.month == month)

        if week is not None:
            conditions.append(GrassrootsArmedWorkRecord.week == week)

        if reporter and reporter.strip():
            conditions.append(
                GrassrootsArmedWorkRecord.reporter.like(f"%{reporter.strip()}%")
            )

        if conditions:
            query = query.filter(and_(*conditions))

        return query.order_by(
            desc(GrassrootsArmedWorkRecord.year),
            desc(GrassrootsArmedWorkRecord.month),
            desc(GrassrootsArmedWorkRecord.week),
        ).all()

    def create_record(self, record_data: Dict[str, Any]) -> GrassrootsArmedWorkRecord:
        """创建新记录"""
        try:
            # 自动生成序号
            max_serial = (
                self.db.query(GrassrootsArmedWorkRecord.serial_number)
                .order_by(desc(GrassrootsArmedWorkRecord.serial_number))
                .first()
            )
            next_serial = (max_serial[0] + 1) if max_serial and max_serial[0] else 1

            # 检查是否存在重复的年月周组合
            existing_record = (
                self.db.query(GrassrootsArmedWorkRecord)
                .filter(
                    and_(
                        GrassrootsArmedWorkRecord.year == record_data["year"],
                        GrassrootsArmedWorkRecord.month == record_data["month"],
                        GrassrootsArmedWorkRecord.week == record_data["week"],
                    )
                )
                .first()
            )

            if existing_record:
                raise ValueError(
                    f"{record_data['year']}年{record_data['month']}月第{record_data['week']}周的记录已存在"
                )

            # 创建新记录
            new_record = GrassrootsArmedWorkRecord(
                serial_number=next_serial, **record_data
            )

            self.db.add(new_record)
            self.db.commit()
            self.db.refresh(new_record)

            return new_record

        except Exception as e:
            self.db.rollback()
            raise e

    def update_record(
        self, record_id: int, update_data: Dict[str, Any]
    ) -> Optional[GrassrootsArmedWorkRecord]:
        """更新记录"""
        try:
            record = self.get_record_by_id(record_id)
            if not record:
                return None

            # 检查年月周组合是否与其他记录重复
            if any(key in update_data for key in ["year", "month", "week"]):
                year = update_data.get("year", record.year)
                month = update_data.get("month", record.month)
                week = update_data.get("week", record.week)

                existing_record = (
                    self.db.query(GrassrootsArmedWorkRecord)
                    .filter(
                        and_(
                            GrassrootsArmedWorkRecord.id != record_id,
                            GrassrootsArmedWorkRecord.year == year,
                            GrassrootsArmedWorkRecord.month == month,
                            GrassrootsArmedWorkRecord.week == week,
                        )
                    )
                    .first()
                )

                if existing_record:
                    raise ValueError(f"{year}年{month}月第{week}周的记录已存在")

            # 更新字段
            for key, value in update_data.items():
                if hasattr(record, key):
                    setattr(record, key, value)

            record.updated_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(record)

            return record

        except Exception as e:
            self.db.rollback()
            raise e

    def delete_record(self, record_id: int) -> bool:
        """删除记录"""
        try:
            record = self.get_record_by_id(record_id)
            if not record:
                return False

            self.db.delete(record)
            self.db.commit()
            return True

        except Exception as e:
            self.db.rollback()
            raise e

    def validate_record_data(self, record_data: Dict[str, Any]) -> tuple[bool, str]:
        """验证记录数据"""
        required_fields = ["year", "month", "week"]

        for field in required_fields:
            if field not in record_data or record_data[field] is None:
                return False, f"{field}是必填字段"

        # 验证年份
        year = record_data["year"]
        if not isinstance(year, int) or year < 1900 or year > 2100:
            return False, "年份必须是1900-2100之间的整数"

        # 验证月份
        month = record_data["month"]
        if not isinstance(month, int) or month < 1 or month > 12:
            return False, "月份必须是1-12之间的整数"

        # 验证周数
        week = record_data["week"]
        if not isinstance(week, int) or week < 1 or week > 5:
            return False, "周数必须是1-5之间的整数"

        return True, ""

    def get_title_by_filter(
        self,
        year: Optional[int] = None,
        month: Optional[int] = None,
        week: Optional[int] = None,
    ) -> str:
        """根据筛选条件生成标题"""
        if year and month and week:
            return f"基层武装部{year}年{month}月份第{week}周工作统计表"
        elif year and month:
            return f"基层武装部{year}年{month}月份工作统计表"
        elif year:
            return f"基层武装部{year}年工作统计表"
        else:
            return "基层武装工作要事志"

    def get_years(self) -> List[int]:
        """获取所有年份"""
        years = (
            self.db.query(GrassrootsArmedWorkRecord.year)
            .distinct()
            .order_by(desc(GrassrootsArmedWorkRecord.year))
            .all()
        )
        return [year[0] for year in years]

    def get_months_by_year(self, year: int) -> List[int]:
        """获取指定年份的所有月份"""
        months = (
            self.db.query(GrassrootsArmedWorkRecord.month)
            .filter(GrassrootsArmedWorkRecord.year == year)
            .distinct()
            .order_by(asc(GrassrootsArmedWorkRecord.month))
            .all()
        )
        return [month[0] for month in months]

    def get_weeks_by_year_month(self, year: int, month: int) -> List[int]:
        """获取指定年月的所有周数"""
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

    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        total_records = self.db.query(GrassrootsArmedWorkRecord).count()

        # 按年份统计
        year_stats = {}
        years = self.get_years()
        for year in years:
            count = (
                self.db.query(GrassrootsArmedWorkRecord)
                .filter(GrassrootsArmedWorkRecord.year == year)
                .count()
            )
            year_stats[year] = count

        return {
            "total_records": total_records,
            "year_stats": year_stats,
            "years": years,
        }


# 创建服务实例
grassroots_armed_work_record_service = GrassrootsArmedWorkRecordService()
