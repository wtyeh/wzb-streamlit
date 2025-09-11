"""
应征入伍人员花名册数据仓库
"""

from datetime import date, datetime
from typing import List, Optional

from sqlalchemy import and_, extract, func
from sqlalchemy.orm import Session

from ..database import get_db_context
from ..models.enlistment_roster import EnlistmentRoster


class EnlistmentRosterRepository:
    """应征入伍人员花名册数据仓库"""

    def __init__(self):
        pass

    def get_all(self) -> List[EnlistmentRoster]:
        """获取所有应征入伍人员记录"""
        with get_db_context() as session:
            rosters = (
                session.query(EnlistmentRoster)
                .order_by(EnlistmentRoster.id.desc())
                .all()
            )
            # 强制加载所有属性，避免延迟加载问题
            for roster in rosters:
                # 访问所有属性以确保它们被加载
                _ = (
                    roster.id,
                    roster.name,
                    roster.gender,
                    roster.ethnicity,
                    roster.id_number,
                    roster.political_status,
                    roster.education_level,
                    roster.home_address,
                    roster.home_phone,
                    roster.party_join_date,
                    roster.remarks,
                    roster.photo,
                    roster.created_at,
                    roster.updated_at,
                )
            # 将对象从session中分离
            for roster in rosters:
                session.expunge(roster)
            return rosters

    def get_by_id(self, roster_id: int) -> Optional[EnlistmentRoster]:
        """根据ID获取应征入伍人员记录"""
        with get_db_context() as session:
            roster = (
                session.query(EnlistmentRoster)
                .filter(EnlistmentRoster.id == roster_id)
                .first()
            )
            if roster:
                # 强制加载所有属性
                _ = (
                    roster.id,
                    roster.name,
                    roster.gender,
                    roster.ethnicity,
                    roster.id_number,
                    roster.political_status,
                    roster.education_level,
                    roster.home_address,
                    roster.home_phone,
                    roster.party_join_date,
                    roster.remarks,
                    roster.photo,
                    roster.created_at,
                    roster.updated_at,
                )
                # 将对象从session中分离
                session.expunge(roster)
            return roster

    def create(self, roster_data: dict) -> EnlistmentRoster:
        """创建应征入伍人员记录"""
        with get_db_context() as session:
            roster = EnlistmentRoster(**roster_data)
            session.add(roster)
            session.commit()
            session.refresh(roster)
            # 强制加载所有属性
            _ = (
                roster.id,
                roster.name,
                roster.gender,
                roster.ethnicity,
                roster.id_number,
                roster.political_status,
                roster.education_level,
                roster.home_address,
                roster.home_phone,
                roster.party_join_date,
                roster.remarks,
                roster.photo,
                roster.created_at,
                roster.updated_at,
            )
            # 将对象从session中分离
            session.expunge(roster)
            return roster

    def update(self, roster_id: int, roster_data: dict) -> Optional[EnlistmentRoster]:
        """更新应征入伍人员记录"""
        with get_db_context() as session:
            roster = (
                session.query(EnlistmentRoster)
                .filter(EnlistmentRoster.id == roster_id)
                .first()
            )
            if roster:
                for key, value in roster_data.items():
                    if hasattr(roster, key):
                        setattr(roster, key, value)
                roster.updated_at = datetime.utcnow()
                session.commit()
                session.refresh(roster)
                # 强制加载所有属性
                _ = (
                    roster.id,
                    roster.name,
                    roster.gender,
                    roster.ethnicity,
                    roster.id_number,
                    roster.political_status,
                    roster.education_level,
                    roster.home_address,
                    roster.home_phone,
                    roster.party_join_date,
                    roster.remarks,
                    roster.photo,
                    roster.created_at,
                    roster.updated_at,
                )
                # 将对象从session中分离
                session.expunge(roster)
            return roster

    def delete(self, roster_id: int) -> bool:
        """删除应征入伍人员记录"""
        with get_db_context() as session:
            roster = (
                session.query(EnlistmentRoster)
                .filter(EnlistmentRoster.id == roster_id)
                .first()
            )
            if roster:
                session.delete(roster)
                session.commit()
                return True
            return False

    def delete_many(self, roster_ids: List[int]) -> int:
        """批量删除应征入伍人员记录"""
        with get_db_context() as session:
            count = (
                session.query(EnlistmentRoster)
                .filter(EnlistmentRoster.id.in_(roster_ids))
                .count()
            )
            session.query(EnlistmentRoster).filter(
                EnlistmentRoster.id.in_(roster_ids)
            ).delete(synchronize_session=False)
            session.commit()
            return count

    def get_counties(self) -> List[str]:
        """获取所有县（区）"""
        with get_db_context() as session:
            counties = (
                session.query(EnlistmentRoster.county)
                .filter(
                    EnlistmentRoster.county.isnot(None), EnlistmentRoster.county != ""
                )
                .distinct()
                .all()
            )
            return [county[0] for county in counties if county[0]]

    def get_towns(self, county: str = None) -> List[str]:
        """获取镇（街道）列表"""
        with get_db_context() as session:
            query = session.query(EnlistmentRoster.town).filter(
                EnlistmentRoster.town.isnot(None), EnlistmentRoster.town != ""
            )
            if county:
                query = query.filter(EnlistmentRoster.county == county)
            towns = query.distinct().all()
            return [town[0] for town in towns if town[0]]

    def get_villages(self, county: str = None, town: str = None) -> List[str]:
        """获取村（社区）列表"""
        with get_db_context() as session:
            query = session.query(EnlistmentRoster.village).filter(
                EnlistmentRoster.village.isnot(None), EnlistmentRoster.village != ""
            )
            if county:
                query = query.filter(EnlistmentRoster.county == county)
            if town:
                query = query.filter(EnlistmentRoster.town == town)
            villages = query.distinct().all()
            return [village[0] for village in villages if village[0]]

    def get_years(self) -> List[int]:
        """获取登记年度列表"""
        with get_db_context() as session:
            years = (
                session.query(EnlistmentRoster.register_year)
                .filter(EnlistmentRoster.register_year.isnot(None))
                .distinct()
                .order_by(EnlistmentRoster.register_year.desc())
                .all()
            )
            return [year[0] for year in years if year[0]]

    def get_months(self) -> List[int]:
        """获取填报月份列表"""
        with get_db_context() as session:
            months = (
                session.query(
                    extract("month", EnlistmentRoster.fill_date).label("month")
                )
                .filter(EnlistmentRoster.fill_date.isnot(None))
                .distinct()
                .order_by("month")
                .all()
            )
            return [month[0] for month in months if month[0]]

    def filter_rosters(
        self,
        county: str = None,
        town: str = None,
        village: str = None,
        register_year: int = None,
        fill_date_start: date = None,
        fill_date_end: date = None,
        name: str = None,
    ) -> List[EnlistmentRoster]:
        """根据条件筛选应征入伍人员"""
        with get_db_context() as session:
            query = session.query(EnlistmentRoster)

            # 地区筛选
            if county:
                query = query.filter(EnlistmentRoster.county == county)
            if town:
                query = query.filter(EnlistmentRoster.town == town)
            if village:
                query = query.filter(EnlistmentRoster.village == village)

            # 年度筛选
            if register_year:
                query = query.filter(EnlistmentRoster.register_year == register_year)

            # 日期范围筛选
            if fill_date_start:
                query = query.filter(EnlistmentRoster.fill_date >= fill_date_start)
            if fill_date_end:
                query = query.filter(EnlistmentRoster.fill_date <= fill_date_end)

            # 姓名筛选
            if name:
                query = query.filter(EnlistmentRoster.name.like(f"%{name}%"))

            rosters = query.order_by(EnlistmentRoster.id.desc()).all()

            # 强制加载所有属性，避免延迟加载问题
            for roster in rosters:
                # 访问所有属性以确保它们被加载
                _ = (
                    roster.id,
                    roster.name,
                    roster.gender,
                    roster.ethnicity,
                    roster.id_number,
                    roster.political_status,
                    roster.education_level,
                    roster.home_address,
                    roster.home_phone,
                    roster.party_join_date,
                    roster.remarks,
                    roster.photo,
                    roster.created_at,
                    roster.updated_at,
                )
            # 将对象从session中分离
            for roster in rosters:
                session.expunge(roster)
            return rosters

    def get_statistics(self) -> dict:
        """获取统计信息"""
        with get_db_context() as session:
            total_count = session.query(EnlistmentRoster).count()

            # 按县统计
            county_stats = (
                session.query(
                    EnlistmentRoster.county,
                    func.count(EnlistmentRoster.id).label("count"),
                )
                .filter(
                    EnlistmentRoster.county.isnot(None), EnlistmentRoster.county != ""
                )
                .group_by(EnlistmentRoster.county)
                .all()
            )

            # 按政治面貌统计
            political_stats = (
                session.query(
                    EnlistmentRoster.political_status,
                    func.count(EnlistmentRoster.id).label("count"),
                )
                .filter(
                    EnlistmentRoster.political_status.isnot(None),
                    EnlistmentRoster.political_status != "",
                )
                .group_by(EnlistmentRoster.political_status)
                .all()
            )

            # 按文化程度统计
            education_stats = (
                session.query(
                    EnlistmentRoster.education_level,
                    func.count(EnlistmentRoster.id).label("count"),
                )
                .filter(
                    EnlistmentRoster.education_level.isnot(None),
                    EnlistmentRoster.education_level != "",
                )
                .group_by(EnlistmentRoster.education_level)
                .all()
            )

            return {
                "total_count": total_count,
                "county_stats": {county: count for county, count in county_stats},
                "political_stats": {status: count for status, count in political_stats},
                "education_stats": {level: count for level, count in education_stats},
            }

    def check_duplicate_id_number(self, id_number: str, exclude_id: int = None) -> bool:
        """检查身份证号是否重复"""
        with get_db_context() as session:
            query = session.query(EnlistmentRoster).filter(
                EnlistmentRoster.id_number == id_number
            )
            if exclude_id:
                query = query.filter(EnlistmentRoster.id != exclude_id)
            return query.first() is not None


# 创建全局实例
enlistment_roster_repository = EnlistmentRosterRepository()
