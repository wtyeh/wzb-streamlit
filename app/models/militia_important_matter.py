"""
民兵要事登记本ORM模型
"""

from datetime import datetime

from sqlalchemy import Column, Date, DateTime, Integer, String, Text
from sqlalchemy.orm import validates

from .base import Base


class MilitiaImportantMatter(Base):
    """民兵要事登记本ORM模型"""

    __tablename__ = "militia_important_matter"

    # 主键
    id = Column(Integer, primary_key=True, autoincrement=True)

    # 序号
    serial_number = Column(Integer, nullable=True, comment="序号")

    # 基本信息
    record_date = Column(Date, nullable=False, comment="年月日")
    weekday = Column(String(10), nullable=True, comment="星期")
    weather = Column(String(50), nullable=True, comment="天气")
    unit = Column(String(200), nullable=False, comment="单位")
    event = Column(String(500), nullable=False, comment="事件")

    # 参加（参训）人数统计
    planned_officers = Column(
        Integer, nullable=True, default=0, comment="应参加专武干部人数"
    )
    planned_militia = Column(
        Integer, nullable=True, default=0, comment="应参加民兵人数"
    )
    planned_total = Column(Integer, nullable=True, default=0, comment="应参加合计人数")
    actual_officers = Column(
        Integer, nullable=True, default=0, comment="实际参加专武干部人数"
    )
    actual_militia = Column(
        Integer, nullable=True, default=0, comment="实际参加民兵人数"
    )
    actual_total = Column(Integer, nullable=True, default=0, comment="实际参加合计人数")
    attendance_rate = Column(String(20), nullable=True, comment="到位率（参训率）")

    # 详细活动安排 - 使用JSON格式存储灵活的时间段
    morning_schedules = Column(Text, nullable=True, comment="上午安排JSON格式")
    afternoon_schedules = Column(Text, nullable=True, comment="下午安排JSON格式")
    evening_schedules = Column(Text, nullable=True, comment="晚上安排JSON格式")

    # 富文本内容字段
    weapon_equipment = Column(Text, nullable=True, comment="动用武器装备情况")
    ammunition_fuel = Column(Text, nullable=True, comment="训练弹药、油料消耗情况")
    work_evaluation = Column(Text, nullable=True, comment="工作（训练）情况讲评")
    other_matters = Column(Text, nullable=True, comment="其他事项")

    # 签字信息
    duty_officer = Column(String(100), nullable=True, comment="值班员（干部）")
    leader_signature = Column(String(100), nullable=True, comment="领导签字")

    # 系统字段
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(
        DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间"
    )

    @validates("event")
    def validate_event(self, key, value):
        """验证事件字段"""
        if not value or not value.strip():
            raise ValueError("事件不能为空")
        return value.strip()

    @validates("unit")
    def validate_unit(self, key, value):
        """验证单位字段"""
        if not value or not value.strip():
            raise ValueError("单位不能为空")
        return value.strip()

    def __repr__(self):
        return f"<MilitiaImportantMatter(id={self.id}, record_date='{self.record_date}', event='{self.event}')>"
