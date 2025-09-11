"""
适龄大学毕业生兵员潜力摸排花名册数据访问层
"""

from typing import List, Optional

from sqlalchemy import and_, desc
from sqlalchemy.orm import Session

from ..database import get_db_session
from ..models.college_graduate_roster import CollegeGraduateRoster


class CollegeGraduateRosterRepository:
    """适龄大学毕业生兵员潜力摸排花名册数据访问层"""

    def __init__(self):
        pass

    def create(self, roster_data: dict) -> Optional[CollegeGraduateRoster]:
        """创建新的摸排花名册记录"""
        try:
            with get_db_session() as session:
                roster = CollegeGraduateRoster(**roster_data)
                session.add(roster)
                session.commit()
                session.refresh(roster)
                return roster
        except Exception as e:
            print(f"创建摸排花名册记录失败: {e}")
            return None

    def get_by_id(self, roster_id: int) -> Optional[CollegeGraduateRoster]:
        """根据ID获取摸排花名册记录"""
        try:
            with get_db_session() as session:
                return (
                    session.query(CollegeGraduateRoster)
                    .filter(CollegeGraduateRoster.id == roster_id)
                    .first()
                )
        except Exception as e:
            print(f"获取摸排花名册记录失败: {e}")
            return None

    def get_all(self) -> List[CollegeGraduateRoster]:
        """获取所有摸排花名册记录"""
        try:
            with get_db_session() as session:
                return (
                    session.query(CollegeGraduateRoster)
                    .order_by(desc(CollegeGraduateRoster.created_at))
                    .all()
                )
        except Exception as e:
            print(f"获取所有摸排花名册记录失败: {e}")
            return []

    def get_by_filters(
        self,
        county: Optional[str] = None,
        town: Optional[str] = None,
        year: Optional[int] = None,
        month: Optional[int] = None,
    ) -> List[CollegeGraduateRoster]:
        """根据筛选条件获取摸排花名册记录"""
        try:
            with get_db_session() as session:
                query = session.query(CollegeGraduateRoster)

                # 应用筛选条件
                if county:
                    query = query.filter(CollegeGraduateRoster.county == county)

                if town:
                    query = query.filter(CollegeGraduateRoster.town == town)

                if year:
                    query = query.filter(CollegeGraduateRoster.year == year)

                if month:
                    query = query.filter(CollegeGraduateRoster.month == month)

                return query.order_by(desc(CollegeGraduateRoster.created_at)).all()
        except Exception as e:
            print(f"根据筛选条件获取摸排花名册记录失败: {e}")
            return []

    def update(self, roster_id: int, roster_data: dict) -> bool:
        """更新摸排花名册记录"""
        try:
            with get_db_session() as session:
                roster = (
                    session.query(CollegeGraduateRoster)
                    .filter(CollegeGraduateRoster.id == roster_id)
                    .first()
                )
                if roster:
                    for key, value in roster_data.items():
                        if hasattr(roster, key):
                            setattr(roster, key, value)
                    session.commit()
                    return True
                return False
        except Exception as e:
            print(f"更新摸排花名册记录失败: {e}")
            return False

    def delete(self, roster_id: int) -> bool:
        """删除摸排花名册记录"""
        try:
            with get_db_session() as session:
                roster = (
                    session.query(CollegeGraduateRoster)
                    .filter(CollegeGraduateRoster.id == roster_id)
                    .first()
                )
                if roster:
                    session.delete(roster)
                    session.commit()
                    return True
                return False
        except Exception as e:
            print(f"删除摸排花名册记录失败: {e}")
            return False

    def get_available_counties(self) -> List[str]:
        """获取所有可用的县"""
        try:
            with get_db_session() as session:
                counties = (
                    session.query(CollegeGraduateRoster.county)
                    .distinct()
                    .filter(CollegeGraduateRoster.county.isnot(None))
                    .filter(CollegeGraduateRoster.county != "")
                    .all()
                )
                result = ["全部"] + [county[0] for county in counties if county[0]]
                return result
        except Exception as e:
            print(f"获取可用县列表失败: {e}")
            return ["全部"]

    def get_available_towns(self, county: Optional[str] = None) -> List[str]:
        """获取指定县的所有可用镇"""
        try:
            with get_db_session() as session:
                query = session.query(CollegeGraduateRoster.town).distinct()

                if county and county != "全部":
                    query = query.filter(CollegeGraduateRoster.county == county)

                towns = (
                    query.filter(CollegeGraduateRoster.town.isnot(None))
                    .filter(CollegeGraduateRoster.town != "")
                    .all()
                )
                result = ["全部"] + [town[0] for town in towns if town[0]]
                return result
        except Exception as e:
            print(f"获取可用镇列表失败: {e}")
            return ["全部"]

    def get_available_years(self) -> List[int]:
        """获取所有可用的年度"""
        try:
            with get_db_session() as session:
                years = (
                    session.query(CollegeGraduateRoster.year)
                    .distinct()
                    .filter(CollegeGraduateRoster.year.isnot(None))
                    .order_by(desc(CollegeGraduateRoster.year))
                    .all()
                )
                result = [0] + [year[0] for year in years if year[0]]  # 0 表示全部
                return result
        except Exception as e:
            print(f"获取可用年度列表失败: {e}")
            return [0]

    def get_available_months(self) -> List[int]:
        """获取所有可用的月份"""
        try:
            with get_db_session() as session:
                months = (
                    session.query(CollegeGraduateRoster.month)
                    .distinct()
                    .filter(CollegeGraduateRoster.month.isnot(None))
                    .order_by(CollegeGraduateRoster.month)
                    .all()
                )
                result = [0] + [month[0] for month in months if month[0]]  # 0 表示全部
                return result
        except Exception as e:
            print(f"获取可用月份列表失败: {e}")
            return [0]

    def count_by_filters(
        self,
        county: Optional[str] = None,
        town: Optional[str] = None,
        year: Optional[int] = None,
        month: Optional[int] = None,
    ) -> int:
        """根据筛选条件统计记录数量"""
        try:
            with get_db_session() as session:
                query = session.query(CollegeGraduateRoster)

                # 应用筛选条件
                if county and county != "全部":
                    query = query.filter(CollegeGraduateRoster.county == county)

                if town and town != "全部":
                    query = query.filter(CollegeGraduateRoster.town == town)

                if year and year != 0:
                    query = query.filter(CollegeGraduateRoster.year == year)

                if month and month != 0:
                    query = query.filter(CollegeGraduateRoster.month == month)

                return query.count()
        except Exception as e:
            print(f"统计摸排花名册记录数量失败: {e}")
            return 0


# 创建全局实例
college_graduate_roster_repository = CollegeGraduateRosterRepository()
