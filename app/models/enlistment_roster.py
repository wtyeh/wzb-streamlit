"""
应征入伍人员花名册ORM模型
"""

from datetime import date, datetime

from sqlalchemy import Column, Date, DateTime, Integer, String, Text
from sqlalchemy.orm import validates

from .base import Base


class EnlistmentRoster(Base):
    """应征入伍人员花名册ORM模型"""

    __tablename__ = "enlistment_roster"

    # 主键
    id = Column(Integer, primary_key=True, autoincrement=True)

    # 序号
    serial_number = Column(Integer, nullable=True, comment="序号")

    # 基本信息
    name = Column(String(100), nullable=False, comment="姓名")
    gender = Column(String(10), nullable=True, comment="性别")
    ethnicity = Column(String(50), nullable=True, comment="民族")
    id_number = Column(String(18), nullable=False, comment="身份证号")
    political_status = Column(String(50), nullable=True, comment="政治面貌")
    education_level = Column(String(50), nullable=True, comment="文化程度")
    home_address = Column(String(500), nullable=True, comment="家庭地址")
    home_phone = Column(String(50), nullable=True, comment="家庭电话")
    party_join_date = Column(Date, nullable=True, comment="入党年月")

    # 备注 - 使用富文本编辑器
    remarks = Column(Text, nullable=True, comment="备注")

    # 其他详细信息（用于新增、编辑、查看弹窗）
    birth_date = Column(Date, nullable=True, comment="出生年月")
    contact_phone = Column(String(50), nullable=True, comment="联系电话")
    email = Column(String(100), nullable=True, comment="电子邮箱")
    work_unit = Column(String(200), nullable=True, comment="工作单位")
    work_position = Column(String(100), nullable=True, comment="工作职务")
    emergency_contact = Column(String(100), nullable=True, comment="紧急联系人")
    emergency_phone = Column(String(50), nullable=True, comment="紧急联系电话")
    photo = Column(String(255), nullable=True, comment="照片路径")

    # 应征相关信息
    enlistment_intention = Column(String(200), nullable=True, comment="入伍意愿")
    preferred_service = Column(String(100), nullable=True, comment="意向兵种")
    physical_condition = Column(String(200), nullable=True, comment="身体状况")
    special_skills = Column(Text, nullable=True, comment="特长技能")

    # 管理信息
    county = Column(String(100), nullable=True, comment="县（区）")
    town = Column(String(100), nullable=True, comment="镇（街道）")
    village = Column(String(100), nullable=True, comment="村（社区）")
    fill_date = Column(Date, nullable=True, comment="填报时间")
    register_year = Column(Integer, nullable=True, comment="登记年度")

    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间"
    )

    @validates("name")
    def validate_name(self, key, value):
        """验证姓名"""
        if value and len(value.strip()) < 2:
            raise ValueError("姓名长度不能少于2个字符")
        return value.strip() if value else value

    @validates("id_number")
    def validate_id_number(self, key, value):
        """验证身份证号"""
        if value and len(value) != 18:
            raise ValueError("身份证号必须是18位")
        return value

    @validates("home_phone", "contact_phone", "emergency_phone")
    def validate_phone(self, key, value):
        """验证电话号码"""
        if value:
            # 允许多种电话号码格式
            cleaned = (
                value.replace("-", "")
                .replace(" ", "")
                .replace("(", "")
                .replace(")", "")
            )
            if not cleaned.isdigit():
                raise ValueError("电话号码格式不正确")
        return value

    @validates("register_year")
    def validate_register_year(self, key, value):
        """验证登记年度"""
        if value and (value < 2000 or value > 2100):
            raise ValueError("登记年度必须在2000-2100之间")
        return value

    def __repr__(self):
        return f"<EnlistmentRoster(id={self.id}, name='{self.name}', county='{self.county}', town='{self.town}')>"
