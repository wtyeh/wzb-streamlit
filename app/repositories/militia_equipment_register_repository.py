"""
民兵装备器材出入库登记本仓储层
"""

from datetime import date, datetime
from typing import Any, Dict, List, Optional

from sqlalchemy import and_, desc, func

from ..database import get_db_session
from ..models.militia_equipment_register import MilitiaEquipmentRegister


class MilitiaEquipmentRegisterRepository:
    """民兵装备器材出入库登记本仓储类"""

    def create(self, register_data: Dict[str, Any]) -> MilitiaEquipmentRegister:
        """创建登记记录"""
        db = get_db_session()
        try:
            register = MilitiaEquipmentRegister(**register_data)
            db.add(register)
            db.commit()
            db.refresh(register)
            # 使用expunge避免LazyLoading错误
            db.expunge(register)
            return register
        finally:
            db.close()

    def get_by_id(self, register_id: int) -> Optional[MilitiaEquipmentRegister]:
        """根据ID获取记录"""
        db = get_db_session()
        try:
            register = (
                db.query(MilitiaEquipmentRegister)
                .filter(MilitiaEquipmentRegister.id == register_id)
                .first()
            )
            if register:
                db.expunge(register)
            return register
        finally:
            db.close()

    def get_all(self) -> List[MilitiaEquipmentRegister]:
        """获取所有记录"""
        db = get_db_session()
        try:
            registers = (
                db.query(MilitiaEquipmentRegister)
                .order_by(desc(MilitiaEquipmentRegister.created_at))
                .all()
            )
            for register in registers:
                db.expunge(register)
            return registers
        finally:
            db.close()

    def update(self, register_id: int, register_data: Dict[str, Any]) -> bool:
        """更新记录"""
        db = get_db_session()
        try:
            register = (
                db.query(MilitiaEquipmentRegister)
                .filter(MilitiaEquipmentRegister.id == register_id)
                .first()
            )
            if register:
                for key, value in register_data.items():
                    if hasattr(register, key):
                        setattr(register, key, value)
                db.commit()
                return True
            return False
        finally:
            db.close()

    def delete(self, register_id: int) -> bool:
        """删除记录"""
        db = get_db_session()
        try:
            register = (
                db.query(MilitiaEquipmentRegister)
                .filter(MilitiaEquipmentRegister.id == register_id)
                .first()
            )
            if register:
                db.delete(register)
                db.commit()
                return True
            return False
        finally:
            db.close()

    def delete_multiple(self, register_ids: List[int]) -> int:
        """批量删除记录"""
        db = get_db_session()
        try:
            deleted_count = (
                db.query(MilitiaEquipmentRegister)
                .filter(MilitiaEquipmentRegister.id.in_(register_ids))
                .delete(synchronize_session=False)
            )
            db.commit()
            return deleted_count
        finally:
            db.close()

    def search(self, filters: Dict[str, Any]) -> List[MilitiaEquipmentRegister]:
        """根据条件搜索记录"""
        db = get_db_session()
        try:
            query = db.query(MilitiaEquipmentRegister)

            # 器材名称筛选
            if filters.get("name"):
                query = query.filter(
                    MilitiaEquipmentRegister.name.contains(filters["name"])
                )

            # 经办人筛选
            if filters.get("handler"):
                query = query.filter(
                    MilitiaEquipmentRegister.handler.contains(filters["handler"])
                )

            # 批准人筛选
            if filters.get("approver"):
                query = query.filter(
                    MilitiaEquipmentRegister.approver.contains(filters["approver"])
                )

            # 出库时间范围筛选
            if filters.get("outbound_start_date"):
                query = query.filter(
                    MilitiaEquipmentRegister.outbound_time
                    >= filters["outbound_start_date"]
                )
            if filters.get("outbound_end_date"):
                query = query.filter(
                    MilitiaEquipmentRegister.outbound_time
                    <= filters["outbound_end_date"]
                )

            # 入库时间范围筛选
            if filters.get("inbound_start_date"):
                query = query.filter(
                    MilitiaEquipmentRegister.inbound_time
                    >= filters["inbound_start_date"]
                )
            if filters.get("inbound_end_date"):
                query = query.filter(
                    MilitiaEquipmentRegister.inbound_time <= filters["inbound_end_date"]
                )

            # 数量范围筛选
            if filters.get("min_quantity") is not None:
                query = query.filter(
                    MilitiaEquipmentRegister.quantity >= filters["min_quantity"]
                )
            if filters.get("max_quantity") is not None:
                query = query.filter(
                    MilitiaEquipmentRegister.quantity <= filters["max_quantity"]
                )

            registers = query.order_by(desc(MilitiaEquipmentRegister.created_at)).all()
            for register in registers:
                db.expunge(register)
            return registers
        finally:
            db.close()

    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        db = get_db_session()
        try:
            total_count = db.query(MilitiaEquipmentRegister).count()

            # 按器材名称统计数量
            equipment_stats = (
                db.query(
                    MilitiaEquipmentRegister.name,
                    func.sum(MilitiaEquipmentRegister.quantity).label("total_quantity"),
                )
                .group_by(MilitiaEquipmentRegister.name)
                .order_by(desc("total_quantity"))
                .limit(10)
                .all()
            )

            # 按经办人统计记录数
            handler_stats = (
                db.query(
                    MilitiaEquipmentRegister.handler,
                    func.count(MilitiaEquipmentRegister.id).label("record_count"),
                )
                .filter(MilitiaEquipmentRegister.handler.isnot(None))
                .group_by(MilitiaEquipmentRegister.handler)
                .order_by(desc("record_count"))
                .limit(10)
                .all()
            )

            return {
                "total_count": total_count,
                "equipment_stats": equipment_stats,
                "handler_stats": handler_stats,
            }
        finally:
            db.close()


# 创建全局实例
militia_equipment_register_repository = MilitiaEquipmentRegisterRepository()
