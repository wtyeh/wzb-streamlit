"""
基干民兵花名册ORM模型
"""
from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship, validates

from .officer import Base


class MilitiaRoster(Base):
    """基干民兵花名册ORM模型"""
    __tablename__ = 'militia_roster'
    
    # 主键
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # 外键关联到民兵表
    militia_id_number = Column(String(18), ForeignKey('militia.id_number'), nullable=False, comment="身份证号（外键）")
    
    # 序号
    serial_number = Column(Integer, nullable=True, comment="序号")
    
    # 花名册特有字段
    year = Column(Integer, nullable=False, comment="年度")
    unit_filter = Column(String(200), nullable=True, comment="筛选单位")
    
    # 详细信息
    gender = Column(String(10), nullable=True, comment="性别")
    political_status = Column(String(50), nullable=True, comment="政治面貌")
    education_level = Column(String(50), nullable=True, comment="文化程度")
    
    # 布尔字段
    is_veteran = Column(Boolean, default=False, comment="是否退伍军人")
    has_military_training = Column(Boolean, default=False, comment="是否参加军事训练")
    is_professional_match = Column(Boolean, default=False, comment="是否专业对口")
    
    # 联系信息
    work_unit = Column(String(200), nullable=True, comment="工作单位")
    contact_phone = Column(String(50), nullable=True, comment="联系电话")
    
    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")
    
    # 关联关系
    militia = relationship("Militia", foreign_keys=[militia_id_number], primaryjoin="MilitiaRoster.militia_id_number == Militia.id_number")
    
    @validates('militia_id_number')
    def validate_militia_id_number(self, key, id_number):
        """验证身份证号"""
        if id_number and len(id_number) not in [15, 18]:
            raise ValueError("身份证号长度必须为15位或18位")
        return id_number
    
    @validates('year')
    def validate_year(self, key, year):
        """验证年度"""
        current_year = datetime.now().year
        if year and (year < 1900 or year > current_year + 10):
            raise ValueError(f"年度必须在1900-{current_year + 10}之间")
        return year
    
    @validates('gender')
    def validate_gender(self, key, gender):
        """验证性别"""
        if gender and gender not in ['男', '女']:
            raise ValueError("性别只能是'男'或'女'")
        return gender
    
    @validates('political_status')
    def validate_political_status(self, key, status):
        """验证政治面貌"""
        valid_status = ['党员', '团员', '群众', '民主党派']
        if status and status not in valid_status:
            raise ValueError(f"政治面貌必须是以下之一：{', '.join(valid_status)}")
        return status
    
    @validates('education_level')
    def validate_education_level(self, key, level):
        """验证文化程度"""
        valid_levels = ['小学', '初中', '高中', '中专', '大专', '本科', '研究生']
        if level and level not in valid_levels:
            raise ValueError(f"文化程度必须是以下之一：{', '.join(valid_levels)}")
        return level
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'militia_id_number': self.militia_id_number,
            'serial_number': self.serial_number,
            'year': self.year,
            'unit_filter': self.unit_filter,
            'gender': self.gender,
            'political_status': self.political_status,
            'education_level': self.education_level,
            'is_veteran': self.is_veteran,
            'has_military_training': self.has_military_training,
            'is_professional_match': self.is_professional_match,
            'work_unit': self.work_unit,
            'contact_phone': self.contact_phone,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
