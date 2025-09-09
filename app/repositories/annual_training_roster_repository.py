"""
年度参训民兵花名册数据访问层
"""

from typing import List, Optional

from sqlalchemy import desc, func
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.annual_training_roster import AnnualTrainingRoster


class AnnualTrainingRosterRepository:
    """年度参训民兵花名册数据访问类"""

    def __init__(self):
        pass

    def get_all_rosters(
        self, db: Optional[Session] = None
    ) -> List[AnnualTrainingRoster]:
        """获取所有年度参训民兵花名册"""
        if db is None:
            db = next(get_db())
        try:
            return (
                db.query(AnnualTrainingRoster)
                .order_by(desc(AnnualTrainingRoster.id))
                .all()
            )
        finally:
            if db:
                db.close()

    def get_roster_by_id(
        self, roster_id: int, db: Optional[Session] = None
    ) -> Optional[AnnualTrainingRoster]:
        """根据ID获取年度参训民兵花名册"""
        if db is None:
            db = next(get_db())
        try:
            return (
                db.query(AnnualTrainingRoster)
                .filter(AnnualTrainingRoster.id == roster_id)
                .first()
            )
        finally:
            if db:
                db.close()

    def create_roster(
        self, roster_data: dict, db: Optional[Session] = None
    ) -> AnnualTrainingRoster:
        """创建年度参训民兵花名册"""
        if db is None:
            db = next(get_db())
        try:
            roster = AnnualTrainingRoster(**roster_data)
            db.add(roster)
            db.commit()
            db.refresh(roster)
            return roster
        finally:
            if db:
                db.close()

    def update_roster(
        self, roster_id: int, roster_data: dict, db: Optional[Session] = None
    ) -> bool:
        """更新年度参训民兵花名册"""
        if db is None:
            db = next(get_db())
        try:
            roster = (
                db.query(AnnualTrainingRoster)
                .filter(AnnualTrainingRoster.id == roster_id)
                .first()
            )
            if roster:
                for key, value in roster_data.items():
                    if hasattr(roster, key):
                        setattr(roster, key, value)
                db.commit()
                return True
            return False
        finally:
            if db:
                db.close()

    def delete_roster(self, roster_id: int, db: Optional[Session] = None) -> bool:
        """删除年度参训民兵花名册"""
        if db is None:
            db = next(get_db())
        try:
            roster = (
                db.query(AnnualTrainingRoster)
                .filter(AnnualTrainingRoster.id == roster_id)
                .first()
            )
            if roster:
                db.delete(roster)
                db.commit()
                return True
            return False
        finally:
            if db:
                db.close()

    def get_rosters_by_filters(
        self,
        year: Optional[int] = None,
        unit: Optional[str] = None,
        db: Optional[Session] = None,
    ) -> List[AnnualTrainingRoster]:
        """根据年度和单位筛选年度参训民兵花名册"""
        if db is None:
            db = next(get_db())
        try:
            query = db.query(AnnualTrainingRoster)

            if year and year != "全部":
                query = query.filter(AnnualTrainingRoster.training_year == year)

            if unit and unit != "全部":
                query = query.filter(AnnualTrainingRoster.training_unit == unit)

            return query.order_by(desc(AnnualTrainingRoster.id)).all()
        finally:
            if db:
                db.close()

    def get_available_years(self, db: Optional[Session] = None) -> List[str]:
        """获取可用的训练年度列表"""
        if db is None:
            db = next(get_db())
        try:
            years = db.query(AnnualTrainingRoster.training_year).distinct().all()
            year_list = ["全部"] + [str(year[0]) for year in years if year[0]]
            return sorted(
                year_list, key=lambda x: 0 if x == "全部" else int(x), reverse=True
            )
        finally:
            if db:
                db.close()

    def get_available_units(self, db: Optional[Session] = None) -> List[str]:
        """获取可用的参训单位列表"""
        if db is None:
            db = next(get_db())
        try:
            units = db.query(AnnualTrainingRoster.training_unit).distinct().all()
            unit_list = ["全部"] + [unit[0] for unit in units if unit[0]]
            return sorted(unit_list, key=lambda x: (x != "全部", x))
        finally:
            if db:
                db.close()

    def batch_delete_rosters(
        self, roster_ids: List[int], db: Optional[Session] = None
    ) -> int:
        """批量删除年度参训民兵花名册"""
        if db is None:
            db = next(get_db())
        try:
            deleted_count = (
                db.query(AnnualTrainingRoster)
                .filter(AnnualTrainingRoster.id.in_(roster_ids))
                .delete()
            )
            db.commit()
            return deleted_count
        finally:
            if db:
                db.close()

    def get_roster_count(self, db: Optional[Session] = None) -> int:
        """获取年度参训民兵花名册总数"""
        if db is None:
            db = next(get_db())
        try:
            return db.query(AnnualTrainingRoster).count()
        finally:
            if db:
                db.close()

    def get_rosters_by_year_and_unit(
        self, year: int, unit: str, db: Optional[Session] = None
    ) -> List[AnnualTrainingRoster]:
        """根据年度和单位获取年度参训民兵花名册"""
        if db is None:
            db = next(get_db())
        try:
            return (
                db.query(AnnualTrainingRoster)
                .filter(
                    AnnualTrainingRoster.training_year == year,
                    AnnualTrainingRoster.training_unit == unit,
                )
                .order_by(desc(AnnualTrainingRoster.id))
                .all()
            )
        finally:
            if db:
                db.close()

    def get_statistics(self, db: Optional[Session] = None) -> dict:
        """获取年度参训民兵花名册统计信息"""
        if db is None:
            db = next(get_db())
        try:
            total_count = db.query(AnnualTrainingRoster).count()

            # 按年度统计
            year_stats = (
                db.query(
                    AnnualTrainingRoster.training_year,
                    func.count(AnnualTrainingRoster.id),
                )
                .group_by(AnnualTrainingRoster.training_year)
                .all()
            )

            # 按单位统计
            unit_stats = (
                db.query(
                    AnnualTrainingRoster.training_unit,
                    func.count(AnnualTrainingRoster.id),
                )
                .group_by(AnnualTrainingRoster.training_unit)
                .all()
            )

            # 合格率统计
            qualified_count = (
                db.query(AnnualTrainingRoster)
                .filter(AnnualTrainingRoster.is_qualified == True)
                .count()
            )

            return {
                "total_count": total_count,
                "year_stats": {str(year): count for year, count in year_stats if year},
                "unit_stats": {unit: count for unit, count in unit_stats if unit},
                "qualified_count": qualified_count,
                "qualified_rate": (
                    round(qualified_count / total_count * 100, 2)
                    if total_count > 0
                    else 0
                ),
            }
        finally:
            if db:
                db.close()


# 创建全局实例
annual_training_roster_repository = AnnualTrainingRosterRepository()
annual_training_roster_repository = AnnualTrainingRosterRepository()
