"""
退伍军人花名册数据仓库
"""

from typing import List, Optional

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.veteran_roster import VeteranRoster


class VeteranRosterRepository:
    """退伍军人花名册数据仓库"""

    def __init__(self):
        self.session = next(get_db())

    def create(self, roster_data: dict) -> VeteranRoster:
        """创建新的退伍军人记录"""
        try:
            roster = VeteranRoster(**roster_data)
            self.session.add(roster)
            self.session.commit()
            # 分离对象避免lazy loading错误
            self.session.expunge(roster)
            return roster
        except SQLAlchemyError as e:
            self.session.rollback()
            raise e

    def get_by_id(self, roster_id: int) -> Optional[VeteranRoster]:
        """根据ID获取退伍军人记录"""
        try:
            roster = (
                self.session.query(VeteranRoster)
                .filter(VeteranRoster.id == roster_id)
                .first()
            )
            if roster:
                self.session.expunge(roster)
            return roster
        except SQLAlchemyError as e:
            raise e

    def get_all(self) -> List[VeteranRoster]:
        """获取所有退伍军人记录"""
        try:
            rosters = (
                self.session.query(VeteranRoster)
                .order_by(VeteranRoster.serial_number.asc())
                .all()
            )
            # 分离所有对象避免lazy loading错误
            for roster in rosters:
                self.session.expunge(roster)
            return rosters
        except SQLAlchemyError as e:
            raise e

    def update(self, roster_id: int, roster_data: dict) -> Optional[VeteranRoster]:
        """更新退伍军人记录"""
        try:
            roster = (
                self.session.query(VeteranRoster)
                .filter(VeteranRoster.id == roster_id)
                .first()
            )
            if roster:
                for key, value in roster_data.items():
                    setattr(roster, key, value)
                self.session.commit()
                self.session.expunge(roster)
                return roster
            return None
        except SQLAlchemyError as e:
            self.session.rollback()
            raise e

    def delete(self, roster_id: int) -> bool:
        """删除退伍军人记录"""
        try:
            roster = (
                self.session.query(VeteranRoster)
                .filter(VeteranRoster.id == roster_id)
                .first()
            )
            if roster:
                self.session.delete(roster)
                self.session.commit()
                return True
            return False
        except SQLAlchemyError as e:
            self.session.rollback()
            raise e

    def delete_multiple(self, roster_ids: List[int]) -> int:
        """批量删除退伍军人记录"""
        try:
            deleted_count = (
                self.session.query(VeteranRoster)
                .filter(VeteranRoster.id.in_(roster_ids))
                .delete(synchronize_session=False)
            )
            self.session.commit()
            return deleted_count
        except SQLAlchemyError as e:
            self.session.rollback()
            raise e

    def get_counties(self) -> List[str]:
        """获取所有县（区）"""
        try:
            counties = (
                self.session.query(VeteranRoster.county)
                .distinct()
                .filter(VeteranRoster.county.isnot(None))
                .all()
            )
            return [county[0] for county in counties if county[0]]
        except SQLAlchemyError as e:
            raise e

    def get_towns(self, county: str = None) -> List[str]:
        """获取所有镇（街道）"""
        try:
            query = (
                self.session.query(VeteranRoster.town)
                .distinct()
                .filter(VeteranRoster.town.isnot(None))
            )
            if county:
                query = query.filter(VeteranRoster.county == county)
            towns = query.all()
            return [town[0] for town in towns if town[0]]
        except SQLAlchemyError as e:
            raise e

    def get_villages(self, county: str = None, town: str = None) -> List[str]:
        """获取所有村（社区）"""
        try:
            query = (
                self.session.query(VeteranRoster.village)
                .distinct()
                .filter(VeteranRoster.village.isnot(None))
            )
            if county:
                query = query.filter(VeteranRoster.county == county)
            if town:
                query = query.filter(VeteranRoster.town == town)
            villages = query.all()
            return [village[0] for village in villages if village[0]]
        except SQLAlchemyError as e:
            raise e

    def get_military_branches(self) -> List[str]:
        """获取所有军兵种"""
        try:
            branches = (
                self.session.query(VeteranRoster.military_branch)
                .distinct()
                .filter(VeteranRoster.military_branch.isnot(None))
                .all()
            )
            return [branch[0] for branch in branches if branch[0]]
        except SQLAlchemyError as e:
            raise e

    def get_by_id_number(
        self, id_number: str, exclude_id: int = None
    ) -> Optional[VeteranRoster]:
        """根据身份证号查找记录（用于重复检查）"""
        try:
            query = self.session.query(VeteranRoster).filter(
                VeteranRoster.id_number == id_number
            )
            if exclude_id:
                query = query.filter(VeteranRoster.id != exclude_id)
            roster = query.first()
            if roster:
                self.session.expunge(roster)
            return roster
        except SQLAlchemyError as e:
            raise e


# 创建全局实例
veteran_roster_repository = VeteranRosterRepository()
