"""
民兵干部花名册仓储层
"""

from datetime import datetime
from typing import Any, Dict, List, Optional

from sqlalchemy import and_, asc, desc, func
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.militia_officer_roster import MilitiaOfficerRoster


class MilitiaOfficerRosterRepository:
    """民兵干部花名册仓储类"""

    def __init__(self):
        self.db = next(get_db())

    def create(self, roster_data: Dict[str, Any]) -> MilitiaOfficerRoster:
        """创建民兵干部花名册记录"""
        roster = MilitiaOfficerRoster(**roster_data)
        self.db.add(roster)
        self.db.commit()
        self.db.refresh(roster)
        return roster

    def get_by_id(self, roster_id: int) -> Optional[MilitiaOfficerRoster]:
        """根据ID获取花名册记录"""
        return (
            self.db.query(MilitiaOfficerRoster)
            .filter(MilitiaOfficerRoster.id == roster_id)
            .first()
        )

    def get_all(self) -> List[MilitiaOfficerRoster]:
        """获取所有花名册记录"""
        return (
            self.db.query(MilitiaOfficerRoster)
            .order_by(asc(MilitiaOfficerRoster.serial_number))
            .all()
        )

    def update(
        self, roster_id: int, update_data: Dict[str, Any]
    ) -> Optional[MilitiaOfficerRoster]:
        """更新花名册记录"""
        roster = self.get_by_id(roster_id)
        if roster:
            for key, value in update_data.items():
                if hasattr(roster, key):
                    setattr(roster, key, value)
            roster.updated_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(roster)
        return roster

    def delete(self, roster_id: int) -> bool:
        """删除花名册记录"""
        roster = self.get_by_id(roster_id)
        if roster:
            self.db.delete(roster)
            self.db.commit()
            return True
        return False

    def get_by_filters(
        self, year: Optional[int] = None, unit: Optional[str] = None, political_status: Optional[str] = None, education_level: Optional[str] = None
    ) -> List[MilitiaOfficerRoster]:
        """根据筛选条件获取花名册记录"""
        query = self.db.query(MilitiaOfficerRoster)

        if year:
            query = query.filter(MilitiaOfficerRoster.year == year)

        if unit:
            query = query.filter(MilitiaOfficerRoster.unit_filter == unit)

        if political_status:
            query = query.filter(MilitiaOfficerRoster.political_status == political_status)

        if education_level:
            query = query.filter(MilitiaOfficerRoster.education_level == education_level)

        return query.order_by(asc(MilitiaOfficerRoster.serial_number)).all()

    def get_available_years(self) -> List[int]:
        """获取可用年度列表"""
        years = self.db.query(MilitiaOfficerRoster.year).distinct().all()
        year_list = [year[0] for year in years if year[0]]
        # 如果没有数据，添加当前年度
        if not year_list:
            current_year = datetime.now().year
            year_list = [current_year]
        return sorted(year_list, reverse=True)

    def get_available_units(self) -> List[str]:
        """获取可用单位列表"""
        units = self.db.query(MilitiaOfficerRoster.unit_filter).distinct().all()
        unit_list = [unit[0] for unit in units if unit[0]]
        # 如果没有数据，添加默认选项
        if not unit_list:
            unit_list = ["全部"]
        return ["全部"] + [unit for unit in unit_list if unit != "全部"]

    def get_statistics(
        self, year: Optional[int] = None, unit: Optional[str] = None
    ) -> Dict[str, Any]:
        """获取统计信息"""
        query = self.db.query(MilitiaOfficerRoster)

        if year:
            query = query.filter(MilitiaOfficerRoster.year == year)

        if unit and unit != "全部":
            query = query.filter(MilitiaOfficerRoster.unit_filter == unit)

        rosters = query.all()

        # 基本统计
        total_count = len(rosters)

        # 性别统计
        gender_stats = {}
        for roster in rosters:
            gender = roster.gender or "未知"
            gender_stats[gender] = gender_stats.get(gender, 0) + 1

        # 政治面貌统计
        political_stats = {}
        for roster in rosters:
            status = roster.political_status or "未知"
            political_stats[status] = political_stats.get(status, 0) + 1

        # 文化程度统计
        education_stats = {}
        for roster in rosters:
            level = roster.education_level or "未知"
            education_stats[level] = education_stats.get(level, 0) + 1

        # 民族统计
        ethnicity_stats = {}
        for roster in rosters:
            ethnicity = roster.ethnicity or "未知"
            ethnicity_stats[ethnicity] = ethnicity_stats.get(ethnicity, 0) + 1

        return {
            "total_rosters": total_count,
            "gender_stats": gender_stats,
            "political_stats": political_stats,
            "education_stats": education_stats,
            "ethnicity_stats": ethnicity_stats,
        }

    def get_next_serial_number(self, year: Optional[int] = None) -> int:
        """获取下一个序号"""
        query = self.db.query(func.max(MilitiaOfficerRoster.serial_number))

        if year:
            query = query.filter(MilitiaOfficerRoster.year == year)

        max_serial = query.scalar()
        return (max_serial or 0) + 1

    def batch_delete_by_filters(
        self, year: Optional[int] = None, unit: Optional[str] = None
    ) -> int:
        """批量删除符合条件的记录"""
        query = self.db.query(MilitiaOfficerRoster)

        if year:
            query = query.filter(MilitiaOfficerRoster.year == year)

        if unit and unit != "全部":
            query = query.filter(MilitiaOfficerRoster.unit_filter == unit)

        count = query.count()
        query.delete(synchronize_session=False)
        self.db.commit()
        return count


# 创建全局实例
militia_officer_roster_repository = MilitiaOfficerRosterRepository()
