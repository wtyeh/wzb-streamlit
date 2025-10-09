"""
适龄大学毕业生兵员潜力摸排花名册ORM模型
"""

from datetime import datetime

from sqlalchemy import Column, Date, DateTime, Integer, String, Text
from sqlalchemy.orm import validates

from .base import Base
from .model_validator import (
    validate_contact_phone,
    validate_id_number,
    validate_month,
    validate_name,
    validate_required_and_field_max_length,
    validate_year,
)


class CollegeGraduateRoster(Base):
    """适龄大学毕业生兵员潜力摸排花名册ORM模型"""

    __tablename__ = "college_graduate_roster"

    # 主键
    id = Column(Integer, primary_key=True, autoincrement=True)

    # 序号
    serial_number = Column(Integer, nullable=True, comment="序号")

    # 基本信息
    name = Column(String(100), nullable=False, comment="姓名")
    id_number = Column(String(18), nullable=False, comment="身份证号")
    political_status = Column(String(50), nullable=True, comment="政治面貌")
    ethnicity = Column(String(50), nullable=True, comment="民族")
    education_level = Column(String(50), nullable=True, comment="学历")
    school_name = Column(String(200), nullable=True, comment="学校名称")
    home_address = Column(String(500), nullable=True, comment="家庭地址")
    contact_phone = Column(String(50), nullable=True, comment="本人及家庭联系电话")

    # 参军意愿情况调查 - 使用富文本编辑器
    military_intention_survey = Column(Text, nullable=True, comment="参军意愿情况调查")

    # 辖区信息
    county = Column(String(100), nullable=True, comment="县")
    town = Column(String(100), nullable=True, comment="镇")

    # 时间筛选字段
    year = Column(Integer, nullable=False, comment="年度")
    month = Column(Integer, nullable=True, comment="月份")

    # 其他信息（用于新增、编辑、查看弹窗）
    photo = Column(String(255), nullable=True, comment="照片路径")
    gender = Column(String(10), nullable=True, comment="性别")
    birth_date = Column(Date, nullable=True, comment="出生年月")
    graduation_date = Column(Date, nullable=True, comment="毕业时间")
    major = Column(String(200), nullable=True, comment="专业")
    email = Column(String(100), nullable=True, comment="电子邮箱")
    emergency_contact = Column(String(100), nullable=True, comment="紧急联系人")
    emergency_phone = Column(String(50), nullable=True, comment="紧急联系电话")
    current_status = Column(String(200), nullable=True, comment="当前状态")
    work_unit = Column(String(200), nullable=True, comment="工作单位")
    work_position = Column(String(100), nullable=True, comment="工作职务")
    family_members = Column(Text, nullable=True, comment="家庭成员情况")
    remarks = Column(Text, nullable=True, comment="备注")

    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间"
    )

    @validates("name")
    def validate_name(self, key, value):
        """验证姓名"""
        return validate_name(value)

    @validates("id_number")
    def validate_id_number(self, key, value):
        """验证身份证号"""
        return validate_id_number(value)

    @validates("contact_phone")
    def validate_contact_phone(self, key, value):
        """验证联系电话"""
        return validate_contact_phone(value)

    @validates("year")
    def validate_year(self, key, value):
        return validate_year(value)

    @validates("month")
    def validate_month(self, key, value):
        return validate_month(value)

    def __repr__(self):
        return f"<CollegeGraduateRoster(id={self.id}, name='{self.name}', county='{self.county}', town='{self.town}')>"
