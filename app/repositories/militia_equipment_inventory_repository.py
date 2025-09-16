"""
民兵装备器材登记簿仓储层
"""

from datetime import datetime
from typing import Any, Dict, List, Optional

from sqlalchemy import and_, func, or_
from sqlalchemy.orm import Session

from ..database import get_db_session
from ..models.militia_equipment_inventory import MilitiaEquipmentInventory


class MilitiaEquipmentInventoryRepository:
    """民兵装备器材登记簿仓储类"""

    def __init__(self):
        pass

    def get_all_inventories(self) -> List[MilitiaEquipmentInventory]:
        """获取所有装备器材登记记录"""
        with get_db_session() as session:
            inventories = (
                session.query(MilitiaEquipmentInventory)
                .order_by(
                    MilitiaEquipmentInventory.serial_number.asc(),
                    MilitiaEquipmentInventory.distribution_time.desc(),
                )
                .all()
            )

            # 确保对象从session中分离
            for inventory in inventories:
                session.expunge(inventory)

            return inventories

    def get_inventory_by_id(
        self, inventory_id: int
    ) -> Optional[MilitiaEquipmentInventory]:
        """根据ID获取装备器材登记记录"""
        with get_db_session() as session:
            inventory = (
                session.query(MilitiaEquipmentInventory)
                .filter(MilitiaEquipmentInventory.id == inventory_id)
                .first()
            )

            if inventory:
                session.expunge(inventory)

            return inventory

    def create_inventory(
        self, inventory_data: Dict[str, Any]
    ) -> MilitiaEquipmentInventory:
        """创建装备器材登记记录"""
        with get_db_session() as session:
            # 自动生成序号
            max_serial = session.query(
                func.max(MilitiaEquipmentInventory.serial_number)
            ).scalar()
            next_serial = (max_serial or 0) + 1

            inventory = MilitiaEquipmentInventory(
                serial_number=next_serial,
                name=inventory_data.get("name"),
                distribution_unit=inventory_data.get("distribution_unit"),
                distribution_time=inventory_data.get("distribution_time"),
                quantity=inventory_data.get("quantity"),
                custodian=inventory_data.get("custodian"),
                remarks=inventory_data.get("remarks"),
            )

            session.add(inventory)
            session.commit()
            session.refresh(inventory)
            session.expunge(inventory)

            return inventory

    def update_inventory(
        self, inventory_id: int, inventory_data: Dict[str, Any]
    ) -> Optional[MilitiaEquipmentInventory]:
        """更新装备器材登记记录"""
        with get_db_session() as session:
            inventory = (
                session.query(MilitiaEquipmentInventory)
                .filter(MilitiaEquipmentInventory.id == inventory_id)
                .first()
            )

            if not inventory:
                return None

            # 更新字段
            for key, value in inventory_data.items():
                if hasattr(inventory, key) and key != "id":
                    setattr(inventory, key, value)

            inventory.updated_at = datetime.now()
            session.commit()
            session.refresh(inventory)
            session.expunge(inventory)

            return inventory

    def delete_inventory(self, inventory_id: int) -> bool:
        """删除装备器材登记记录"""
        with get_db_session() as session:
            inventory = (
                session.query(MilitiaEquipmentInventory)
                .filter(MilitiaEquipmentInventory.id == inventory_id)
                .first()
            )

            if not inventory:
                return False

            session.delete(inventory)
            session.commit()
            return True

    def delete_multiple_inventories(self, inventory_ids: List[int]) -> int:
        """批量删除装备器材登记记录"""
        with get_db_session() as session:
            deleted_count = (
                session.query(MilitiaEquipmentInventory)
                .filter(MilitiaEquipmentInventory.id.in_(inventory_ids))
                .delete(synchronize_session=False)
            )

            session.commit()
            return deleted_count

    def search_inventories(
        self, filters: Dict[str, Any]
    ) -> List[MilitiaEquipmentInventory]:
        """根据条件搜索装备器材登记记录"""
        with get_db_session() as session:
            query = session.query(MilitiaEquipmentInventory)

            # 名称筛选
            if filters.get("name"):
                query = query.filter(
                    MilitiaEquipmentInventory.name.like(f"%{filters['name']}%")
                )

            # 配发单位筛选
            if filters.get("distribution_unit"):
                query = query.filter(
                    MilitiaEquipmentInventory.distribution_unit.like(
                        f"%{filters['distribution_unit']}%"
                    )
                )

            # 保管人筛选
            if filters.get("custodian"):
                query = query.filter(
                    MilitiaEquipmentInventory.custodian.like(
                        f"%{filters['custodian']}%"
                    )
                )

            # 数量范围筛选
            if filters.get("min_quantity") is not None:
                query = query.filter(
                    MilitiaEquipmentInventory.quantity >= filters["min_quantity"]
                )

            if filters.get("max_quantity") is not None:
                query = query.filter(
                    MilitiaEquipmentInventory.quantity <= filters["max_quantity"]
                )

            # 配发时间范围筛选
            if filters.get("distribution_start_date"):
                query = query.filter(
                    MilitiaEquipmentInventory.distribution_time
                    >= filters["distribution_start_date"]
                )

            if filters.get("distribution_end_date"):
                query = query.filter(
                    MilitiaEquipmentInventory.distribution_time
                    <= filters["distribution_end_date"]
                )

            inventories = query.order_by(
                MilitiaEquipmentInventory.serial_number.asc(),
                MilitiaEquipmentInventory.distribution_time.desc(),
            ).all()

            # 确保对象从session中分离
            for inventory in inventories:
                session.expunge(inventory)

            return inventories

    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        with get_db_session() as session:
            # 基础统计
            total_records = session.query(MilitiaEquipmentInventory).count()
            total_quantity = (
                session.query(func.sum(MilitiaEquipmentInventory.quantity)).scalar()
                or 0
            )

            # 按配发单位统计
            unit_stats = (
                session.query(
                    MilitiaEquipmentInventory.distribution_unit,
                    func.count(MilitiaEquipmentInventory.id).label("count"),
                    func.sum(MilitiaEquipmentInventory.quantity).label(
                        "total_quantity"
                    ),
                )
                .group_by(MilitiaEquipmentInventory.distribution_unit)
                .all()
            )

            # 按器材类型统计
            equipment_stats = (
                session.query(
                    MilitiaEquipmentInventory.name,
                    func.count(MilitiaEquipmentInventory.id).label("count"),
                    func.sum(MilitiaEquipmentInventory.quantity).label(
                        "total_quantity"
                    ),
                )
                .group_by(MilitiaEquipmentInventory.name)
                .all()
            )

            # 按月份统计
            monthly_stats = (
                session.query(
                    func.date_format(
                        MilitiaEquipmentInventory.distribution_time, "%Y-%m"
                    ).label("month"),
                    func.count(MilitiaEquipmentInventory.id).label(
                        "distribution_count"
                    ),
                    func.sum(MilitiaEquipmentInventory.quantity).label(
                        "distribution_quantity"
                    ),
                )
                .filter(MilitiaEquipmentInventory.distribution_time.isnot(None))
                .group_by(
                    func.date_format(
                        MilitiaEquipmentInventory.distribution_time, "%Y-%m"
                    )
                )
                .order_by("month")
                .all()
            )

            return {
                "total_records": total_records,
                "total_quantity": total_quantity,
                "unit_stats": [
                    {
                        "unit": unit or "未知",
                        "count": count,
                        "total_quantity": total_quantity or 0,
                    }
                    for unit, count, total_quantity in unit_stats
                ],
                "equipment_stats": [
                    {
                        "name": name or "未知",
                        "count": count,
                        "total_quantity": total_quantity or 0,
                    }
                    for name, count, total_quantity in equipment_stats
                ],
                "monthly_stats": [
                    {
                        "month": month or "未知",
                        "distribution_count": distribution_count,
                        "distribution_quantity": distribution_quantity or 0,
                    }
                    for month, distribution_count, distribution_quantity in monthly_stats
                ],
            }


# 创建仓储实例
militia_equipment_inventory_repository = MilitiaEquipmentInventoryRepository()
militia_equipment_inventory_repository = MilitiaEquipmentInventoryRepository()
