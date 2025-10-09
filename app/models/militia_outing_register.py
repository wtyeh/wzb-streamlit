"""
民兵外出登记本ORM模型
"""

from datetime import date, datetime

from app.models.model_validator import (
    validate_contact_phone,
    validate_field_max_length,
    validate_name,
)
from sqlalchemy import Boolean, Column, Date, DateTime, Integer, String, Text
from sqlalchemy.orm import validates

from .base import Base


class MilitiaOutingRegister(Base):
    """民兵外出登记本ORM模型"""

    __tablename__ = "militia_outing_register"

    # 主键
    id = Column(Integer, primary_key=True, autoincrement=True, comment="主键ID")

    # 基本信息
    name = Column(String(100), nullable=False, comment="姓名")
    position = Column(String(100), nullable=True, comment="部职别")

    # 外出信息
    outing_reason = Column(String(200), nullable=False, comment="外出事由")
    outing_location = Column(String(200), nullable=False, comment="外出地点")
    outing_date = Column(Date, nullable=False, comment="外出时间")
    planned_return_date = Column(Date, nullable=True, comment="拟外出时间")
    contact_phone = Column(String(50), nullable=True, comment="联系电话")
    actual_return_date = Column(Date, nullable=True, comment="归队时间")

    # 管理字段
    unit_filter = Column(String(100), nullable=True, comment="所属单位")
    year = Column(Integer, nullable=True, comment="年度")

    # 备注
    remarks = Column(Text, nullable=True, comment="备注")

    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间"
    )

    @validates("name")
    def validate_name(self, key, name):
        return validate_name(name, "姓名")

    @validates("outing_reason")
    def validate_outing_reason(self, key, reason):
        return validate_field_max_length(reason, "外出事由", 200)

    @validates("outing_location")
    def validate_outing_location(self, key, location):
        return validate_field_max_length(location, "外出地点", 200)

    @validates("contact_phone")
    def validate_contact_phone(self, key, phone):
        return validate_contact_phone(phone)

    def __repr__(self):
        return f"<MilitiaOutingRegister(id={self.id}, name='{self.name}', outing_reason='{self.outing_reason}')>"
