"""
民兵要事登记本仓储层
"""

from datetime import date, datetime
from typing import List, Optional

from sqlalchemy import and_, desc, extract, func, or_
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.militia_important_matter import MilitiaImportantMatter


class MilitiaImportantMatterRepository:
    """民兵要事登记本仓储类"""

    def __init__(self):
        pass

    def get_all(self, session: Session) -> List[MilitiaImportantMatter]:
        """获取所有要事登记记录"""
        return (
            session.query(MilitiaImportantMatter)
            .order_by(
                desc(MilitiaImportantMatter.record_date),
                desc(MilitiaImportantMatter.id),
            )
            .all()
        )

    def get_by_id(
        self, session: Session, matter_id: int
    ) -> Optional[MilitiaImportantMatter]:
        """根据ID获取要事登记记录"""
        return (
            session.query(MilitiaImportantMatter)
            .filter(MilitiaImportantMatter.id == matter_id)
            .first()
        )

    def get_by_filters(
        self,
        session: Session,
        year: Optional[int] = None,
        unit: Optional[str] = None,
    ) -> List[MilitiaImportantMatter]:
        """根据筛选条件获取要事登记记录"""
        query = session.query(MilitiaImportantMatter)

        # 年份筛选
        if year and year != "全部":
            try:
                year_int = int(year) if isinstance(year, str) else year
                query = query.filter(
                    extract("year", MilitiaImportantMatter.record_date) == year_int
                )
            except (ValueError, TypeError):
                pass  # 忽略无效年份

        # 单位筛选
        if unit and unit != "全部":
            query = query.filter(MilitiaImportantMatter.unit.like(f"%{unit}%"))

        return query.order_by(
            desc(MilitiaImportantMatter.record_date), desc(MilitiaImportantMatter.id)
        ).all()

    def create(self, session: Session, matter_data: dict) -> MilitiaImportantMatter:
        """创建新的要事登记记录"""
        # 获取下一个序号
        max_serial = session.query(
            func.max(MilitiaImportantMatter.serial_number)
        ).scalar()
        next_serial = (max_serial or 0) + 1

        matter = MilitiaImportantMatter(serial_number=next_serial, **matter_data)

        session.add(matter)
        session.commit()
        session.refresh(matter)
        return matter

    def update(
        self, session: Session, matter_id: int, matter_data: dict
    ) -> Optional[MilitiaImportantMatter]:
        """更新要事登记记录"""
        matter = self.get_by_id(session, matter_id)
        if not matter:
            return None

        for key, value in matter_data.items():
            if hasattr(matter, key):
                setattr(matter, key, value)

        matter.updated_at = datetime.now()
        session.commit()
        session.refresh(matter)
        return matter

    def delete(self, session: Session, matter_id: int) -> bool:
        """删除要事登记记录"""
        matter = self.get_by_id(session, matter_id)
        if not matter:
            return False

        session.delete(matter)
        session.commit()
        return True

    def get_available_years(self, session: Session) -> List[int]:
        """获取可用的年份列表"""
        years = (
            session.query(
                extract("year", MilitiaImportantMatter.record_date).label("year")
            )
            .distinct()
            .filter(MilitiaImportantMatter.record_date.isnot(None))
            .order_by(desc("year"))
            .all()
        )

        result = [int(year.year) for year in years if year.year]
        if not result:
            result = [datetime.now().year]

        return ["全部"] + result

    def get_available_units(self, session: Session) -> List[str]:
        """获取可用的单位列表"""
        units = (
            session.query(MilitiaImportantMatter.unit)
            .distinct()
            .filter(
                MilitiaImportantMatter.unit.isnot(None),
                MilitiaImportantMatter.unit != "",
            )
            .order_by(MilitiaImportantMatter.unit)
            .all()
        )

        result = [unit.unit for unit in units if unit.unit and unit.unit.strip()]
        unique_units = list(dict.fromkeys(result))  # 去重保持顺序

        return ["全部"] + unique_units

    def search(
        self,
        session: Session,
        keyword: str,
        year: Optional[int] = None,
        unit: Optional[str] = None,
    ) -> List[MilitiaImportantMatter]:
        """搜索要事登记记录"""
        query = session.query(MilitiaImportantMatter)

        # 关键词搜索
        if keyword:
            keyword_pattern = f"%{keyword}%"
            query = query.filter(
                or_(
                    MilitiaImportantMatter.event.like(keyword_pattern),
                    MilitiaImportantMatter.unit.like(keyword_pattern),
                    MilitiaImportantMatter.duty_officer.like(keyword_pattern),
                    MilitiaImportantMatter.leader_signature.like(keyword_pattern),
                    MilitiaImportantMatter.weapon_equipment.like(keyword_pattern),
                    MilitiaImportantMatter.work_evaluation.like(keyword_pattern),
                )
            )

        # 年份筛选
        if year:
            query = query.filter(
                extract("year", MilitiaImportantMatter.record_date) == year
            )

        # 单位筛选
        if unit and unit != "全部":
            query = query.filter(MilitiaImportantMatter.unit.like(f"%{unit}%"))

        return query.order_by(
            desc(MilitiaImportantMatter.record_date), desc(MilitiaImportantMatter.id)
        ).all()

    def get_count(self, session: Session) -> int:
        """获取要事登记记录总数"""
        return session.query(MilitiaImportantMatter).count()

    def get_statistics(self, session: Session, year: Optional[int] = None) -> dict:
        """获取要事登记统计信息"""
        query = session.query(MilitiaImportantMatter)

        if year:
            query = query.filter(
                extract("year", MilitiaImportantMatter.record_date) == year
            )

        total_count = query.count()

        # 按单位统计
        unit_stats = (
            session.query(
                MilitiaImportantMatter.unit,
                func.count(MilitiaImportantMatter.id).label("count"),
            )
            .filter(
                extract("year", MilitiaImportantMatter.record_date) == year
                if year
                else True
            )
            .group_by(MilitiaImportantMatter.unit)
            .order_by(desc("count"))
            .all()
        )

        # 按月份统计
        month_stats = (
            session.query(
                extract("month", MilitiaImportantMatter.record_date).label("month"),
                func.count(MilitiaImportantMatter.id).label("count"),
            )
            .filter(
                extract("year", MilitiaImportantMatter.record_date) == year
                if year
                else True
            )
            .group_by("month")
            .order_by("month")
            .all()
        )

        return {
            "total_count": total_count,
            "unit_stats": [
                {"unit": stat.unit, "count": stat.count} for stat in unit_stats
            ],
            "month_stats": [
                {"month": int(stat.month) if stat.month else 0, "count": stat.count}
                for stat in month_stats
            ],
        }


# 创建全局仓储实例
militia_important_matter_repository = MilitiaImportantMatterRepository()
