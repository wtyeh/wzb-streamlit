"""
战备物资库一览表仓储层
"""

from typing import Any, Dict, List, Optional

from sqlalchemy import and_, desc, func

from ..database import get_db_session
from ..models.war_readiness_supply_inventory import WarReadinessSupplyInventory


class WarReadinessSupplyInventoryRepository:
    """战备物资库一览表仓储类"""

    def create(self, supply_data: Dict[str, Any]) -> WarReadinessSupplyInventory:
        """创建战备物资记录"""
        db = get_db_session()
        try:
            supply = WarReadinessSupplyInventory(**supply_data)
            db.add(supply)
            db.commit()
            db.refresh(supply)
            return supply
        finally:
            db.close()

    def get_by_id(self, supply_id: int) -> Optional[WarReadinessSupplyInventory]:
        """根据ID获取记录"""
        db = get_db_session()
        try:
            return (
                db.query(WarReadinessSupplyInventory)
                .filter(WarReadinessSupplyInventory.id == supply_id)
                .first()
            )
        finally:
            db.close()

    def get_all(self) -> List[WarReadinessSupplyInventory]:
        """获取所有记录"""
        db = get_db_session()
        try:
            return (
                db.query(WarReadinessSupplyInventory)
                .order_by(WarReadinessSupplyInventory.serial_number)
                .all()
            )
        finally:
            db.close()

    def get_supplies_by_filters(
        self,
        category: Optional[str] = None,
        supply_name: Optional[str] = None,
        unit: Optional[str] = None,
    ) -> List[WarReadinessSupplyInventory]:
        """根据条件筛选物资记录"""
        db = get_db_session()
        try:
            query = db.query(WarReadinessSupplyInventory)

            conditions = []
            if category:
                conditions.append(WarReadinessSupplyInventory.category.contains(category))
            if supply_name:
                conditions.append(WarReadinessSupplyInventory.supply_name.contains(supply_name))
            if unit:
                conditions.append(WarReadinessSupplyInventory.unit.contains(unit))

            if conditions:
                query = query.filter(and_(*conditions))

            return query.order_by(WarReadinessSupplyInventory.serial_number).all()
        finally:
            db.close()

    def update(
        self, supply_id: int, supply_data: Dict[str, Any]
    ) -> Optional[WarReadinessSupplyInventory]:
        """更新物资记录"""
        db = get_db_session()
        try:
            supply = (
                db.query(WarReadinessSupplyInventory)
                .filter(WarReadinessSupplyInventory.id == supply_id)
                .first()
            )

            if not supply:
                return None

            for key, value in supply_data.items():
                setattr(supply, key, value)

            db.commit()
            db.refresh(supply)
            return supply
        finally:
            db.close()

    def delete(self, supply_id: int) -> bool:
        """删除物资记录"""
        db = get_db_session()
        try:
            supply = (
                db.query(WarReadinessSupplyInventory)
                .filter(WarReadinessSupplyInventory.id == supply_id)
                .first()
            )

            if not supply:
                return False

            db.delete(supply)
            db.commit()
            return True
        finally:
            db.close()

    def delete_multiple(self, supply_ids: List[int]) -> bool:
        """批量删除物资记录"""
        db = get_db_session()
        try:
            deleted_count = (
                db.query(WarReadinessSupplyInventory)
                .filter(WarReadinessSupplyInventory.id.in_(supply_ids))
                .delete(synchronize_session=False)
            )
            db.commit()
            return deleted_count > 0
        finally:
            db.close()

    def get_next_serial_number(self) -> int:
        """获取下一个序号"""
        db = get_db_session()
        try:
            max_serial = (
                db.query(func.max(WarReadinessSupplyInventory.serial_number))
                .scalar()
            )
            return (max_serial or 0) + 1
        finally:
            db.close()

    def get_unique_categories(self) -> List[str]:
        """获取所有分类"""
        db = get_db_session()
        try:
            categories = (
                db.query(WarReadinessSupplyInventory.category)
                .distinct()
                .filter(WarReadinessSupplyInventory.category.isnot(None))
                .order_by(WarReadinessSupplyInventory.category)
                .all()
            )
            return [category[0] for category in categories]
        finally:
            db.close()

    def get_unique_units(self) -> List[str]:
        """获取所有单位"""
        db = get_db_session()
        try:
            units = (
                db.query(WarReadinessSupplyInventory.unit)
                .distinct()
                .filter(WarReadinessSupplyInventory.unit.isnot(None))
                .order_by(WarReadinessSupplyInventory.unit)
                .all()
            )
            return [unit[0] for unit in units]
        finally:
            db.close()


# 创建全局仓储实例
war_readiness_supply_inventory_repository = WarReadinessSupplyInventoryRepository()