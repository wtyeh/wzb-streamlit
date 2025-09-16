"""
民兵装备器材出入库登记本ORM模型
"""

from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String, Text
from sqlalchemy.orm import validates

from .base import Base


class MilitiaEquipmentRegister(Base):
    """民兵装备器材出入库登记本ORM模型"""

    __tablename__ = "militia_equipment_register"

    # 主键
    id = Column(Integer, primary_key=True, autoincrement=True)

    # 序号
    serial_number = Column(Integer, nullable=True, comment="序号")

    # 基本信息
    name = Column(String(200), nullable=False, comment="器材名称")
    outbound_time = Column(DateTime, nullable=True, comment="出库时间")
    inbound_time = Column(DateTime, nullable=True, comment="入库时间")
    quantity = Column(Integer, nullable=True, comment="数量")
    handler = Column(String(100), nullable=True, comment="经办人")
    approver = Column(String(100), nullable=True, comment="批准人")

    # 备注（使用富文本编辑）
    remarks = Column(Text, nullable=True, comment="备注")

    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间"
    )

    @validates("name")
    def validate_name(self, key, value):
        """验证器材名称"""
        if value and len(value.strip()) < 1:
            raise ValueError("器材名称不能为空")
        return value.strip() if value else value

    @validates("quantity")
    def validate_quantity(self, key, value):
        """验证数量"""
        if value is not None and value < 0:
            raise ValueError("数量不能为负数")
        return value

    @validates("handler")
    def validate_handler(self, key, value):
        """验证经办人"""
        if value and len(value.strip()) < 2:
            raise ValueError("经办人姓名长度不能少于2个字符")
        return value.strip() if value else value

    @validates("approver")
    def validate_approver(self, key, value):
        """验证批准人"""
        if value and len(value.strip()) < 2:
            raise ValueError("批准人姓名长度不能少于2个字符")
        return value.strip() if value else value

    def __repr__(self):
        return f"<MilitiaEquipmentRegister(id={self.id}, name='{self.name}', handler='{self.handler}')>"
