"""
民兵干部花名册ORM模型
"""
from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String, Date
from sqlalchemy.orm import validates

from .officer import Base


class MilitiaOfficerRoster(Base):
    """民兵干部花名册ORM模型"""
    __tablename__ = 'militia_officer_roster'
    
    # 主键
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # 序号
    serial_number = Column(Integer, nullable=True, comment="序号")
    
    # 基本信息
    name = Column(String(100), nullable=False, comment="姓名")
    position = Column(String(100), nullable=True, comment="担任民兵干部职别")
    gender = Column(String(10), nullable=True, comment="性别")
    birth_date = Column(Date, nullable=True, comment="出生年月")
    ethnicity = Column(String(50), nullable=True, comment="民族")
    political_status = Column(String(50), nullable=True, comment="政治面貌")
    education_level = Column(String(50), nullable=True, comment="文化程度")
    
    # 工作信息
    work_unit = Column(String(200), nullable=True, comment="工作单位")
    work_position = Column(String(100), nullable=True, comment="工作职别")
    
    # 联系信息
    address = Column(String(500), nullable=True, comment="家庭住址")
    contact_phone = Column(String(50), nullable=True, comment="联系电话")
    
    # 其他信息（用于新增、编辑、查看弹窗）
    photo = Column(String(255), nullable=True, comment="照片路径")
    id_number = Column(String(18), nullable=True, comment="身份证号")
    email = Column(String(100), nullable=True, comment="电子邮箱")
    emergency_contact = Column(String(100), nullable=True, comment="紧急联系人")
    emergency_phone = Column(String(50), nullable=True, comment="紧急联系电话")
    remarks = Column(String(500), nullable=True, comment="备注")
    
    # 花名册管理字段
    year = Column(Integer, nullable=False, comment="年度")
    unit_filter = Column(String(200), nullable=True, comment="筛选单位")
    
    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")
    
    @validates('name')
    def validate_name(self, key, value):
        """验证姓名"""
        if value and len(value.strip()) < 2:
            raise ValueError("姓名长度不能少于2个字符")
        return value.strip() if value else value
    
    @validates('contact_phone')
    def validate_contact_phone(self, key, value):
        """验证联系电话"""
        if value and not value.replace('-', '').replace(' ', '').isdigit():
            raise ValueError("联系电话格式不正确")
        return value
    
    @validates('id_number')
    def validate_id_number(self, key, value):
        """验证身份证号"""
        if value and len(value) != 18:
            raise ValueError("身份证号必须是18位")
        return value
    
    def __repr__(self):
        return f"<MilitiaOfficerRoster(id={self.id}, name='{self.name}', position='{self.position}')>"
