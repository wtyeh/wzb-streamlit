"""
普通民兵花名册仓储层
"""

from datetime import date, datetime
from typing import Any, Dict, List, Optional

from sqlalchemy import and_, desc, func

from ..database import get_db_session
from ..models.ordinary_militia_roster import OrdinaryMilitiaRoster


class OrdinaryMilitiaRosterRepository:
    def get_available_political_statuses(self) -> List[str]:
        """获取所有可用的政治面貌（去重且非空）"""
        db = get_db_session()
        try:
            result = (
                db.query(OrdinaryMilitiaRoster.political_status)
                .filter(OrdinaryMilitiaRoster.political_status.isnot(None))
                .filter(OrdinaryMilitiaRoster.political_status != "")
                .distinct()
                .all()
            )
            return [r[0] for r in result if r[0]]
        finally:
            db.close()
    """普通民兵花名册仓储类"""

    def create(self, roster_data: Dict[str, Any]) -> OrdinaryMilitiaRoster:
        """创建普通民兵花名册记录"""
        db = get_db_session()
        try:
            roster = OrdinaryMilitiaRoster(**roster_data)
            db.add(roster)
            db.commit()
            db.refresh(roster)
            return roster
        finally:
            db.close()

    def get_by_id(self, roster_id: int) -> Optional[OrdinaryMilitiaRoster]:
        """根据ID获取记录"""
        db = get_db_session()
        try:
            return (
                db.query(OrdinaryMilitiaRoster)
                .filter(OrdinaryMilitiaRoster.id == roster_id)
                .first()
            )
        finally:
            db.close()

    def get_all(self) -> List[OrdinaryMilitiaRoster]:
        """获取所有记录"""
        db = get_db_session()
        try:
            return (
                db.query(OrdinaryMilitiaRoster)
                .order_by(desc(OrdinaryMilitiaRoster.created_at))
                .all()
            )
        finally:
            db.close()

    def get_statistics(
        self,
        county: Optional[str] = None,
        town: Optional[str] = None,
        village: Optional[str] = None,
    ) -> Dict[str, int]:
        """获取统计信息"""
        db = get_db_session()
        try:
            query = db.query(OrdinaryMilitiaRoster)

            # 添加筛选条件
            filters = []
            if county:
                filters.append(OrdinaryMilitiaRoster.county == county)
            if town:
                filters.append(OrdinaryMilitiaRoster.town == town)
            if village:
                filters.append(OrdinaryMilitiaRoster.village == village)

            if filters:
                query = query.filter(and_(*filters))

            total_count = query.count()
            veteran_count = query.filter(
                OrdinaryMilitiaRoster.is_veteran == True
            ).count()
            committee_count = query.filter(
                OrdinaryMilitiaRoster.is_committee_member == True
            ).count()

            return {
                "total": total_count,
                "veterans": veteran_count,
                "committee_members": committee_count,
            }
        finally:
            db.close()

    def update(
        self, roster_id: int, roster_data: Dict[str, Any]
    ) -> Optional[OrdinaryMilitiaRoster]:
        """更新记录"""
        db = get_db_session()
        try:
            roster = (
                db.query(OrdinaryMilitiaRoster)
                .filter(OrdinaryMilitiaRoster.id == roster_id)
                .first()
            )
            if roster:
                for key, value in roster_data.items():
                    if hasattr(roster, key):
                        setattr(roster, key, value)
                roster.updated_at = datetime.now()
                db.commit()
                db.refresh(roster)
            return roster
        finally:
            db.close()

    def delete(self, roster_id: int) -> bool:
        """删除记录"""
        db = get_db_session()
        try:
            roster = (
                db.query(OrdinaryMilitiaRoster)
                .filter(OrdinaryMilitiaRoster.id == roster_id)
                .first()
            )
            if roster:
                db.delete(roster)
                db.commit()
                return True
            return False
        finally:
            db.close()

    def get_rosters_by_filters(
        self,
        county: Optional[str] = None,
        town: Optional[str] = None,
        village: Optional[str] = None,
        fill_date_start: Optional[date] = None,
        fill_date_end: Optional[date] = None,
        name_search: Optional[str] = None,
    ) -> List[OrdinaryMilitiaRoster]:
        """根据筛选条件获取记录"""
        db = get_db_session()
        try:
            query = db.query(OrdinaryMilitiaRoster)

            # 添加筛选条件
            filters = []
            if county:
                filters.append(OrdinaryMilitiaRoster.county == county)
            if town:
                filters.append(OrdinaryMilitiaRoster.town == town)
            if village:
                filters.append(OrdinaryMilitiaRoster.village == village)
            if fill_date_start:
                filters.append(OrdinaryMilitiaRoster.fill_date >= fill_date_start)
            if fill_date_end:
                filters.append(OrdinaryMilitiaRoster.fill_date <= fill_date_end)
            if name_search:
                filters.append(OrdinaryMilitiaRoster.name.contains(name_search))

            if filters:
                query = query.filter(and_(*filters))

            return query.order_by(OrdinaryMilitiaRoster.serial_number).all()
        finally:
            db.close()

    def get_counties(self) -> List[str]:
        """获取所有县（区）"""
        db = get_db_session()
        try:
            result = (
                db.query(OrdinaryMilitiaRoster.county)
                .filter(OrdinaryMilitiaRoster.county.isnot(None))
                .distinct()
                .all()
            )
            return [r[0] for r in result if r[0]]
        finally:
            db.close()

    def get_towns(self, county: Optional[str] = None) -> List[str]:
        """获取镇（街道）列表"""
        db = get_db_session()
        try:
            query = db.query(OrdinaryMilitiaRoster.town).filter(
                OrdinaryMilitiaRoster.town.isnot(None)
            )
            if county:
                query = query.filter(OrdinaryMilitiaRoster.county == county)
            result = query.distinct().all()
            return [r[0] for r in result if r[0]]
        finally:
            db.close()

    def get_villages(
        self, county: Optional[str] = None, town: Optional[str] = None
    ) -> List[str]:
        """获取村（社区）列表"""
        db = get_db_session()
        try:
            query = db.query(OrdinaryMilitiaRoster.village).filter(
                OrdinaryMilitiaRoster.village.isnot(None)
            )
            if county:
                query = query.filter(OrdinaryMilitiaRoster.county == county)
            if town:
                query = query.filter(OrdinaryMilitiaRoster.town == town)
            result = query.distinct().all()
            return [r[0] for r in result if r[0]]
        finally:
            db.close()

    def get_next_serial_number(self, county: str, town: str, village: str) -> int:
        """获取下一个序号"""
        db = get_db_session()
        try:
            max_serial = (
                db.query(func.max(OrdinaryMilitiaRoster.serial_number))
                .filter(
                    and_(
                        OrdinaryMilitiaRoster.county == county,
                        OrdinaryMilitiaRoster.town == town,
                        OrdinaryMilitiaRoster.village == village,
                    )
                )
                .scalar()
            )
            return (max_serial or 0) + 1
        finally:
            db.close()

    def get_fill_dates(self) -> List[date]:
        """获取所有填报时间列表"""
        db = get_db_session()
        try:
            result = (
                db.query(OrdinaryMilitiaRoster.fill_date)
                .filter(OrdinaryMilitiaRoster.fill_date.isnot(None))
                .distinct()
                .order_by(desc(OrdinaryMilitiaRoster.fill_date))
                .all()
            )
            return [r[0] for r in result if r[0]]
        finally:
            db.close()

    def delete_multiple(self, roster_ids: List[int]) -> int:
        """批量删除记录"""
        db = get_db_session()
        try:
            deleted_count = (
                db.query(OrdinaryMilitiaRoster)
                .filter(OrdinaryMilitiaRoster.id.in_(roster_ids))
                .delete(synchronize_session=False)
            )
            db.commit()
            return deleted_count
        finally:
            db.close()


# 创建全局实例
ordinary_militia_roster_repository = OrdinaryMilitiaRosterRepository()
