"""
民兵装备器材登记簿服务层
"""

from datetime import datetime
from typing import Any, Dict, List, Optional

from ..models.militia_equipment_inventory import MilitiaEquipmentInventory
from ..repositories.militia_equipment_inventory_repository import (
    militia_equipment_inventory_repository,
)


class MilitiaEquipmentInventoryService:
    """民兵装备器材登记簿服务类"""

    def __init__(self):
        self.repository = militia_equipment_inventory_repository

    def get_all_inventories(self) -> List[MilitiaEquipmentInventory]:
        """获取所有装备器材登记记录"""
        return self.repository.get_all_inventories()

    def get_inventory_by_id(
        self, inventory_id: int
    ) -> Optional[MilitiaEquipmentInventory]:
        """根据ID获取装备器材登记记录"""
        return self.repository.get_inventory_by_id(inventory_id)

    def create_inventory(
        self, inventory_data: Dict[str, Any]
    ) -> MilitiaEquipmentInventory:
        """创建装备器材登记记录"""
        # 验证数据
        errors = self.validate_inventory_data(inventory_data)
        if errors:
            raise ValueError(f"验证失败: {'; '.join(errors)}")

        return self.repository.create_inventory(inventory_data)

    def update_inventory(
        self, inventory_id: int, inventory_data: Dict[str, Any]
    ) -> Optional[MilitiaEquipmentInventory]:
        """更新装备器材登记记录"""
        # 验证数据
        errors = self.validate_inventory_data(inventory_data)
        if errors:
            raise ValueError(f"验证失败: {'; '.join(errors)}")

        return self.repository.update_inventory(inventory_id, inventory_data)

    def delete_inventory(self, inventory_id: int) -> bool:
        """删除装备器材登记记录"""
        return self.repository.delete_inventory(inventory_id)

    def delete_multiple_inventories(self, inventory_ids: List[int]) -> int:
        """批量删除装备器材登记记录"""
        return self.repository.delete_multiple_inventories(inventory_ids)

    def search_inventories(
        self, filters: Dict[str, Any]
    ) -> List[MilitiaEquipmentInventory]:
        """根据条件搜索装备器材登记记录"""
        return self.repository.search_inventories(filters)

    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        return self.repository.get_statistics()

    def validate_inventory_data(self, inventory_data: Dict[str, Any]) -> List[str]:
        """验证装备器材登记数据"""
        errors = []

        # 验证必填字段
        name = (
            inventory_data.get("name", "").strip() if inventory_data.get("name") else ""
        )
        if not name:
            errors.append("器材名称不能为空")

        # 验证数量
        quantity = inventory_data.get("quantity")
        if quantity is not None and quantity < 0:
            errors.append("数量不能为负数")

        # 验证配发时间
        distribution_time = inventory_data.get("distribution_time")
        if distribution_time and distribution_time > datetime.now():
            errors.append("配发时间不能大于当前时间")

        # 验证字段长度
        if name and len(name) > 100:
            errors.append("器材名称长度不能超过100个字符")

        distribution_unit = (
            inventory_data.get("distribution_unit", "").strip()
            if inventory_data.get("distribution_unit")
            else ""
        )
        if distribution_unit and len(distribution_unit) > 100:
            errors.append("配发单位长度不能超过100个字符")

        custodian = (
            inventory_data.get("custodian", "").strip()
            if inventory_data.get("custodian")
            else ""
        )
        if custodian and len(custodian) > 50:
            errors.append("保管人长度不能超过50个字符")

        return errors

    def get_distribution_units(self) -> List[str]:
        """获取所有配发单位"""
        inventories = self.repository.get_all_inventories()
        units = set()
        for inventory in inventories:
            if inventory.distribution_unit:
                units.add(inventory.distribution_unit)
        return sorted(list(units))

    def get_custodians(self) -> List[str]:
        """获取所有保管人"""
        inventories = self.repository.get_all_inventories()
        custodians = set()
        for inventory in inventories:
            if inventory.custodian:
                custodians.add(inventory.custodian)
        return sorted(list(custodians))

    def get_equipment_names(self) -> List[str]:
        """获取所有器材名称"""
        inventories = self.repository.get_all_inventories()
        names = set()
        for inventory in inventories:
            if inventory.name:
                names.add(inventory.name)
        return sorted(list(names))


# 创建服务实例
militia_equipment_inventory_service = MilitiaEquipmentInventoryService()
# 创建服务实例
militia_equipment_inventory_service = MilitiaEquipmentInventoryService()
