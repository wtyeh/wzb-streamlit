"""
民兵装备器材登记簿数据模型
"""

from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String, Text

from .base import Base


class MilitiaEquipmentInventory(Base):
    """民兵装备器材登记簿模型"""

    __tablename__ = "militia_equipment_inventory"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="主键ID")
    serial_number = Column(Integer, comment="序号")
    name = Column(String(100), nullable=False, comment="器材名称")
    distribution_unit = Column(String(100), comment="配发单位")
    distribution_time = Column(DateTime, comment="配发时间")
    quantity = Column(Integer, comment="数量")
    custodian = Column(String(50), comment="保管人")
    remarks = Column(Text, comment="备注")

    # 管理字段
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(
        DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间"
    )

    def __repr__(self):
        return f"<MilitiaEquipmentInventory(id={self.id}, name='{self.name}', distribution_unit='{self.distribution_unit}')>"

    def __repr__(self):
        return f"<MilitiaEquipmentInventory(id={self.id}, name='{self.name}', distribution_unit='{self.distribution_unit}')>"
