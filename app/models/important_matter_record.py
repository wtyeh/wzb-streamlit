"""
重要事项登记模型
"""

from datetime import datetime
from typing import Optional

from sqlalchemy import Column, DateTime, Integer, String, Text
from sqlalchemy.orm import validates

from .base import Base


class ImportantMatterRecord(Base):
    """重要事项登记模型"""

    __tablename__ = "important_matter_records"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="记录ID")
    serial_number = Column(Integer, unique=True, nullable=False, comment="序号")

    # 时间字段
    year = Column(Integer, nullable=False, comment="年份")
    month = Column(Integer, nullable=False, comment="月份")
    week = Column(Integer, nullable=False, comment="第几周")

    # 重要事项内容（富文本）
    superior_inspection = Column(Text, comment="上级检查")
    important_meeting = Column(Text, comment="重要会议")
    major_activity = Column(Text, comment="大项活动")
    training_task = Column(Text, comment="演训任务")

    # 系统字段
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(
        DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间"
    )

    @validates("year")
    def validate_year(self, key, year):
        """验证年份"""
        if year is not None:
            current_year = datetime.now().year
            if year < 2000 or year > current_year + 10:
                raise ValueError(f"年份必须在2000-{current_year + 10}之间")
        return year

    @validates("month")
    def validate_month(self, key, month):
        """验证月份"""
        if month is not None:
            if month < 1 or month > 12:
                raise ValueError("月份必须在1-12之间")
        return month

    @validates("week")
    def validate_week(self, key, week):
        """验证周数"""
        if week is not None:
            if week < 1 or week > 5:
                raise ValueError("周数必须在1-5之间")
        return week

    def __repr__(self):
        return f"<ImportantMatterRecord(id={self.id}, year={self.year}, month={self.month}, week={self.week})>"

    def to_dict(self):
        """转换为字典"""
        return {
            "id": self.id,
            "serial_number": self.serial_number,
            "year": self.year,
            "month": self.month,
            "week": self.week,
            "superior_inspection": self.superior_inspection,
            "important_meeting": self.important_meeting,
            "major_activity": self.major_activity,
            "training_task": self.training_task,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
