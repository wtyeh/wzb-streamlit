"""
民兵要事登记本ORM模型
"""

from datetime import datetime

from sqlalchemy import Column, Date, DateTime, Integer, String, Text
from sqlalchemy.orm import validates

from .officer import Base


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

    # 详细活动安排 - 上午
    morning_9_content = Column(String(500), nullable=True, comment="上午9:00内容")
    morning_9_location = Column(String(200), nullable=True, comment="上午9:00地点")
    morning_9_planned = Column(
        Integer, nullable=True, default=0, comment="上午9:00应到"
    )
    morning_9_actual = Column(Integer, nullable=True, default=0, comment="上午9:00实到")
    morning_9_rate = Column(String(20), nullable=True, comment="上午9:00到课率")

    morning_10_content = Column(String(500), nullable=True, comment="上午10:00内容")
    morning_10_location = Column(String(200), nullable=True, comment="上午10:00地点")
    morning_10_planned = Column(
        Integer, nullable=True, default=0, comment="上午10:00应到"
    )
    morning_10_actual = Column(
        Integer, nullable=True, default=0, comment="上午10:00实到"
    )
    morning_10_rate = Column(String(20), nullable=True, comment="上午10:00到课率")

    morning_11_content = Column(String(500), nullable=True, comment="上午11:00内容")
    morning_11_location = Column(String(200), nullable=True, comment="上午11:00地点")
    morning_11_planned = Column(
        Integer, nullable=True, default=0, comment="上午11:00应到"
    )
    morning_11_actual = Column(
        Integer, nullable=True, default=0, comment="上午11:00实到"
    )
    morning_11_rate = Column(String(20), nullable=True, comment="上午11:00到课率")

    # 详细活动安排 - 下午
    afternoon_13_content = Column(String(500), nullable=True, comment="下午13:00内容")
    afternoon_13_location = Column(String(200), nullable=True, comment="下午13:00地点")
    afternoon_13_planned = Column(
        Integer, nullable=True, default=0, comment="下午13:00应到"
    )
    afternoon_13_actual = Column(
        Integer, nullable=True, default=0, comment="下午13:00实到"
    )
    afternoon_13_rate = Column(String(20), nullable=True, comment="下午13:00到课率")

    afternoon_14_content = Column(String(500), nullable=True, comment="下午14:00内容")
    afternoon_14_location = Column(String(200), nullable=True, comment="下午14:00地点")
    afternoon_14_planned = Column(
        Integer, nullable=True, default=0, comment="下午14:00应到"
    )
    afternoon_14_actual = Column(
        Integer, nullable=True, default=0, comment="下午14:00实到"
    )
    afternoon_14_rate = Column(String(20), nullable=True, comment="下午14:00到课率")

    afternoon_15_content = Column(String(500), nullable=True, comment="下午15:00内容")
    afternoon_15_location = Column(String(200), nullable=True, comment="下午15:00地点")
    afternoon_15_planned = Column(
        Integer, nullable=True, default=0, comment="下午15:00应到"
    )
    afternoon_15_actual = Column(
        Integer, nullable=True, default=0, comment="下午15:00实到"
    )
    afternoon_15_rate = Column(String(20), nullable=True, comment="下午15:00到课率")

    # 详细活动安排 - 晚上
    evening_19_content = Column(String(500), nullable=True, comment="晚上19:00内容")
    evening_19_location = Column(String(200), nullable=True, comment="晚上19:00地点")
    evening_19_planned = Column(
        Integer, nullable=True, default=0, comment="晚上19:00应到"
    )
    evening_19_actual = Column(
        Integer, nullable=True, default=0, comment="晚上19:00实到"
    )
    evening_19_rate = Column(String(20), nullable=True, comment="晚上19:00到课率")

    evening_20_content = Column(String(500), nullable=True, comment="晚上20:00内容")
    evening_20_location = Column(String(200), nullable=True, comment="晚上20:00地点")
    evening_20_planned = Column(
        Integer, nullable=True, default=0, comment="晚上20:00应到"
    )
    evening_20_actual = Column(
        Integer, nullable=True, default=0, comment="晚上20:00实到"
    )
    evening_20_rate = Column(String(20), nullable=True, comment="晚上20:00到课率")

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
