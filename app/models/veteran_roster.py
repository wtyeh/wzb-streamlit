"""
退伍军人花名册ORM模型
"""

from datetime import datetime

from sqlalchemy import Boolean, Column, Date, DateTime, Integer, String, Text
from sqlalchemy.orm import validates

from .base import Base


class VeteranRoster(Base):
    """退伍军人花名册ORM模型"""

    __tablename__ = "veteran_roster"

    # 主键
    id = Column(Integer, primary_key=True, autoincrement=True)

    # 序号
    serial_number = Column(Integer, nullable=True, comment="序号")

    # 基本信息
    name = Column(String(100), nullable=False, comment="姓名")
    alias = Column(String(100), nullable=True, comment="别名")
    ethnicity = Column(String(50), nullable=True, comment="民族")
    id_number = Column(String(18), nullable=False, comment="身份证号")
    political_status = Column(String(50), nullable=True, comment="政治面貌")
    education_level = Column(String(50), nullable=True, comment="文化程度")

    # 地址信息
    household_registration = Column(String(500), nullable=True, comment="户籍地")
    home_address = Column(String(500), nullable=True, comment="家庭住址")

    # 联系信息
    contact_person = Column(String(100), nullable=True, comment="联系人")
    contact_phone = Column(String(50), nullable=True, comment="联系电话")

    # 工作信息
    work_unit = Column(String(200), nullable=True, comment="工作单位")

    # 军事信息
    enlistment_date = Column(Date, nullable=True, comment="入伍年月")
    enlistment_location = Column(String(200), nullable=True, comment="入伍地")
    military_branch = Column(String(100), nullable=True, comment="军兵种")
    discharge_unit = Column(String(200), nullable=True, comment="退役部队")
    professional_category = Column(String(100), nullable=True, comment="专业类别")
    professional_name = Column(String(100), nullable=True, comment="专业名称")
    military_rank = Column(String(50), nullable=True, comment="军衔")
    discharge_date = Column(Date, nullable=True, comment="退伍年月")
    reserve_service_status = Column(
        String(100), nullable=True, comment="是否服预备役情况"
    )

    # 管理字段
    county = Column(String(100), nullable=False, comment="县（区）")
    town = Column(String(100), nullable=False, comment="镇（街道）")
    village = Column(String(100), nullable=False, comment="村（社区）")
    fill_date = Column(Date, nullable=True, comment="填报时间")

    # 其他信息
    gender = Column(String(10), nullable=True, comment="性别")
    birth_date = Column(Date, nullable=True, comment="出生年月")
    photo = Column(String(500), nullable=True, comment="照片路径")
    email = Column(String(100), nullable=True, comment="电子邮箱")
    emergency_contact = Column(String(100), nullable=True, comment="紧急联系人")
    emergency_phone = Column(String(50), nullable=True, comment="紧急联系电话")

    # 备注（富文本）
    remarks = Column(Text, nullable=True, comment="备注")

    # 时间戳
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(
        DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间"
    )

    @validates("id_number")
    def validate_id_number(self, key, value):
        """验证身份证号格式"""
        if value and len(value.strip()) not in [15, 18]:
            raise ValueError("身份证号长度必须是15位或18位")
        return value.strip() if value else None

    @validates("name")
    def validate_name(self, key, value):
        """验证姓名不能为空"""
        if not value or not value.strip():
            raise ValueError("姓名不能为空")
        return value.strip()

    def __repr__(self):
        return f"<VeteranRoster(id={self.id}, name='{self.name}', military_branch='{self.military_branch}')>"
