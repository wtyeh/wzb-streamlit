"""
战备物资库一览表数据模型
"""

from datetime import datetime

from app.models.model_validator import validate_non_negative_integer, validate_required
from sqlalchemy import Column, DateTime, Integer, String, Text
from sqlalchemy.orm import validates

from .base import Base


class WarReadinessSupplyInventory(Base):
    """战备物资库一览表模型"""

    __tablename__ = "war_readiness_supply_inventory"

    id = Column(Integer, primary_key=True, index=True)
    serial_number = Column(Integer, unique=True, index=True, comment="序号")

    # 基本信息
    category = Column(String(100), nullable=False, comment="分类")
    supply_name = Column(String(200), nullable=False, comment="物资名称")
    unit = Column(String(50), nullable=False, comment="单位")
    quantity = Column(Integer, nullable=False, default=0, comment="数量")

    # 备注信息
    remarks = Column(Text, comment="备注")

    # 系统字段
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间"
    )

    @validates("category")
    def validate_category(self, key, category):
        return validate_required(category, "分类")

    @validates("supply_name")
    def validate_supply_name(self, key, supply_name):
        return validate_required(supply_name, "物资名称")

    @validates("unit")
    def validate_unit(self, key, unit):
        return validate_required(unit, "单位")

    @validates("quantity")
    def validate_quantity(self, key, quantity):
        return validate_required(quantity, "数量") and validate_non_negative_integer(
            quantity
        )

    def __repr__(self):
        return f"<WarReadinessSupplyInventory(id={self.id}, category='{self.category}', supply_name='{self.supply_name}', quantity={self.quantity})>"

    def to_dict(self):
        """转换为字典"""
        return {
            "id": self.id,
            "serial_number": self.serial_number,
            "category": self.category,
            "supply_name": self.supply_name,
            "unit": self.unit,
            "quantity": self.quantity,
            "remarks": self.remarks,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
