"""
年度参训民兵花名册数据模型
"""

from datetime import date, datetime

from app.models.model_validator import validate_name
from sqlalchemy import Boolean, Column, Date, DateTime, Integer, String, Text
from sqlalchemy.orm import validates

from .base import Base


class AnnualTrainingRoster(Base):
    """年度参训民兵花名册模型"""

    __tablename__ = "annual_training_rosters"

    id = Column(Integer, primary_key=True, index=True)
    serial_number = Column(Integer, comment="序号")

    # 基本信息
    name = Column(String(50), nullable=False, comment="姓名")
    position = Column(String(100), comment="部职别")  # 民兵职务
    id_number = Column(String(18), comment="身份证号")
    gender = Column(String(10), comment="性别")
    birth_date = Column(Date, comment="出生年月")
    ethnicity = Column(String(20), comment="民族")
    political_status = Column(String(30), comment="政治面貌")
    education_level = Column(String(20), comment="文化程度")

    # 训练信息
    training_year = Column(Integer, comment="训练年度")
    training_start_date = Column(Date, comment="训练开始时间")
    training_end_date = Column(Date, comment="训练结束时间")
    training_days = Column(Integer, comment="训练天数")
    training_content = Column(Text, comment="训练内容")
    training_location = Column(String(200), comment="组训地点")
    training_unit = Column(String(100), comment="参训单位")
    training_result = Column(String(20), comment="训练成绩")
    is_qualified = Column(Boolean, default=False, comment="是否合格")

    # 工作信息
    work_unit = Column(String(200), comment="工作单位")
    work_position = Column(String(100), comment="工作职务")
    address = Column(String(500), comment="家庭住址")
    contact_phone = Column(String(20), comment="联系电话")

    # 其他信息
    militia_unit = Column(String(100), comment="所属民兵组织")
    remarks = Column(Text, comment="备注")
    photo = Column(String(500), comment="照片路径")

    # 年度和单位过滤字段（用于筛选）
    year = Column(Integer, comment="年度")
    unit_filter = Column(String(100), comment="单位")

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
        return f"<AnnualTrainingRoster(id={self.id}, name='{self.name}', year={self.training_year})>"
