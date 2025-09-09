"""
普通民兵花名册ORM模型
"""

from datetime import datetime

from sqlalchemy import Boolean, Column, Date, DateTime, Integer, String
from sqlalchemy.orm import validates

from .officer import Base


class OrdinaryMilitiaRoster(Base):
    """普通民兵花名册ORM模型"""

    __tablename__ = "ordinary_militia_roster"

    # 主键
    id = Column(Integer, primary_key=True, autoincrement=True)

    # 序号
    serial_number = Column(Integer, nullable=True, comment="序号")

    # 基本信息
    name = Column(String(100), nullable=False, comment="姓名")
    position = Column(String(100), nullable=True, comment="职务")
    id_number = Column(String(18), nullable=True, comment="身份证号")
    political_status = Column(String(50), nullable=True, comment="政治面貌")
    is_veteran = Column(
        Boolean, default=False, nullable=False, comment="是否为退役军人"
    )

    # 工作信息
    work_unit = Column(String(200), nullable=True, comment="工作单位")
    work_position = Column(String(100), nullable=True, comment="工作职务")

    # 联系信息
    contact_phone = Column(String(50), nullable=True, comment="联系电话")

    # 两委成员信息
    is_committee_member = Column(
        Boolean, default=False, nullable=False, comment="是否为'两委'成员"
    )

    # 其他详细信息（用于新增、编辑、查看弹窗）
    gender = Column(String(10), nullable=True, comment="性别")
    birth_date = Column(Date, nullable=True, comment="出生年月")
    ethnicity = Column(String(50), nullable=True, comment="民族")
    education_level = Column(String(50), nullable=True, comment="文化程度")
    address = Column(String(500), nullable=True, comment="家庭住址")
    photo = Column(String(255), nullable=True, comment="照片路径")
    email = Column(String(100), nullable=True, comment="电子邮箱")
    emergency_contact = Column(String(100), nullable=True, comment="紧急联系人")
    emergency_phone = Column(String(50), nullable=True, comment="紧急联系电话")

    # 退役军人详细信息
    military_branch = Column(String(100), nullable=True, comment="原服役部队")
    discharge_date = Column(Date, nullable=True, comment="退役时间")
    military_rank = Column(String(50), nullable=True, comment="退役时军衔")

    # 两委成员详细信息
    committee_position = Column(String(100), nullable=True, comment="两委职务")
    committee_term_start = Column(Date, nullable=True, comment="任职开始时间")
    committee_term_end = Column(Date, nullable=True, comment="任职结束时间")

    # 备注
    remarks = Column(String(500), nullable=True, comment="备注")

    # 花名册管理字段
    county = Column(String(100), nullable=True, comment="县（区）")
    town = Column(String(100), nullable=True, comment="镇（街道）")
    village = Column(String(100), nullable=True, comment="村（社区）")
    fill_date = Column(Date, nullable=True, comment="填报时间")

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

    @validates("contact_phone")
    def validate_contact_phone(self, key, value):
        """验证联系电话"""
        if (
            value
            and not value.replace("-", "")
            .replace(" ", "")
            .replace("(", "")
            .replace(")", "")
            .isdigit()
        ):
            raise ValueError("联系电话格式不正确")
        return value

    @validates("id_number")
    def validate_id_number(self, key, value):
        """验证身份证号"""
        if value and len(value) != 18:
            raise ValueError("身份证号必须是18位")
        return value

    def __repr__(self):
        return f"<OrdinaryMilitiaRoster(id={self.id}, name='{self.name}', position='{self.position}')>"
