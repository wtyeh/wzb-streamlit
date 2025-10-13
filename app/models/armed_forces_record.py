"""
武装要事记录本模型
"""

from datetime import datetime

from app.models.model_validator import validate_name
from sqlalchemy import Column, DateTime, Integer, String, Text
from sqlalchemy.orm import validates

from .base import Base


class ArmedForcesRecord(Base):
    """武装要事记录本模型"""

    __tablename__ = "armed_forces_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    serial_number = Column(Integer, nullable=False, comment="序号")
    name = Column(String(200), nullable=False, comment="名称")
    occurrence_time = Column(DateTime, nullable=False, comment="发生时间")
    day_of_week = Column(String(10), comment="星期几")
    weather = Column(String(100), comment="天气")
    recorder = Column(String(100), comment="记录人")
    location = Column(String(200), nullable=False, comment="地点")
    personnel = Column(String(500), nullable=False, comment="人员")
    equipment_used = Column(String(500), comment="动用装备")
    brief_process = Column(Text, comment="简要经过")
    attachments = Column(Text, comment="佐证资料附件信息(JSON格式)")

    # 系统字段
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(
        DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间"
    )

    @validates("name")
    def validate_name(self, key, value):
        """验证姓名"""
        return validate_name(value)

    def __repr__(self):
        return f"<ArmedForcesRecord(id={self.id}, name='{self.name}', occurrence_time='{self.occurrence_time}')>"

    def to_dict(self):
        """转换为字典"""
        return {
            "id": self.id,
            "serial_number": self.serial_number,
            "name": self.name,
            "occurrence_time": (
                self.occurrence_time.isoformat() if self.occurrence_time else None
            ),
            "day_of_week": self.day_of_week,
            "weather": self.weather,
            "recorder": self.recorder,
            "location": self.location,
            "personnel": self.personnel,
            "equipment_used": self.equipment_used,
            "brief_process": self.brief_process,
            "attachments": self.attachments,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
