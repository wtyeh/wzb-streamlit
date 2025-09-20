"""
战备物资库一览表服务层
"""

from typing import Any, Dict, List, Optional

from ..models.war_readiness_supply_inventory import WarReadinessSupplyInventory
from ..repositories.war_readiness_supply_inventory_repository import (
    war_readiness_supply_inventory_repository,
)


class WarReadinessSupplyInventoryService:
    """战备物资库一览表服务类"""

    def __init__(self):
        self.repository = war_readiness_supply_inventory_repository

    def create_supply(self, supply_data: Dict[str, Any]) -> WarReadinessSupplyInventory:
        """创建战备物资记录"""
        # 设置序号
        if "serial_number" not in supply_data or not supply_data["serial_number"]:
            supply_data["serial_number"] = self.repository.get_next_serial_number()

        return self.repository.create(supply_data)

    def get_supply_by_id(self, supply_id: int) -> Optional[WarReadinessSupplyInventory]:
        """根据ID获取物资记录"""
        return self.repository.get_by_id(supply_id)

    def get_all_supplies(self) -> List[WarReadinessSupplyInventory]:
        """获取所有物资记录"""
        return self.repository.get_all()

    def search_supplies(
        self,
        category: Optional[str] = None,
        supply_name: Optional[str] = None,
        unit: Optional[str] = None,
    ) -> List[WarReadinessSupplyInventory]:
        """根据条件搜索物资记录"""
        return self.repository.get_supplies_by_filters(category, supply_name, unit)

    def update_supply(
        self, supply_id: int, supply_data: Dict[str, Any]
    ) -> Optional[WarReadinessSupplyInventory]:
        """更新物资记录"""
        return self.repository.update(supply_id, supply_data)

    def delete_supply(self, supply_id: int) -> bool:
        """删除物资记录"""
        return self.repository.delete(supply_id)

    def delete_multiple_supplies(self, supply_ids: List[int]) -> bool:
        """批量删除物资记录"""
        return self.repository.delete_multiple(supply_ids)

    def get_unique_categories(self) -> List[str]:
        """获取所有分类"""
        return self.repository.get_unique_categories()

    def get_unique_units(self) -> List[str]:
        """获取所有单位"""
        return self.repository.get_unique_units()

    def export_to_csv(
        self,
        category: Optional[str] = None,
        supply_name: Optional[str] = None,
        unit: Optional[str] = None,
    ) -> str:
        """导出为CSV格式"""
        supplies = self.search_supplies(category, supply_name, unit)
        
        csv_content = "序号,分类,物资名称,单位,数量,备注\n"
        for supply in supplies:
            # 清理备注中的HTML标签和换行符
            remarks = supply.remarks or ""
            remarks = remarks.replace('"', '""').replace('\n', ' ').replace('\r', '')
            
            csv_content += f'"{supply.serial_number}","{supply.category}","{supply.supply_name}","{supply.unit}","{supply.quantity}","{remarks}"\n'
        
        return csv_content

    def get_summary_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        all_supplies = self.get_all_supplies()
        
        total_count = len(all_supplies)
        total_quantity = sum(supply.quantity for supply in all_supplies)
        
        # 按分类统计
        category_stats = {}
        for supply in all_supplies:
            category = supply.category
            if category not in category_stats:
                category_stats[category] = {"count": 0, "quantity": 0}
            category_stats[category]["count"] += 1
            category_stats[category]["quantity"] += supply.quantity
        
        return {
            "total_count": total_count,
            "total_quantity": total_quantity,
            "category_stats": category_stats,
        }


# 创建全局服务实例
war_readiness_supply_inventory_service = WarReadinessSupplyInventoryService()