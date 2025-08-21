"""
专武干部数据模型 - 使用SQLAlchemy ORM
"""
from datetime import date, datetime
from typing import Optional

from sqlalchemy import Column, Date, DateTime, Integer, String, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import validates

Base = declarative_base()


class Officer(Base):
    """专武干部ORM模型"""
    __tablename__ = 'officers'
    
    # 主键
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # 基本信息
    name = Column(String(100), nullable=False, comment="姓名")
    photo = Column(String(255), nullable=True, comment="照片路径")
    birth_date = Column(Date, nullable=True, comment="出生年月")
    position = Column(String(100), nullable=True, comment="职务")
    contact = Column(String(200), nullable=True, comment="联系方式")
    
    # 任职信息
    start_date = Column(Date, nullable=True, comment="任职时间")
    service_experience = Column(Text, nullable=True, comment="服役经历")
    training = Column(Text, nullable=True, comment="培训情况")
    qualification = Column(Text, nullable=True, comment="资格认证情况")
    
    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")
    
    @validates('name')
    def validate_name(self, key, name):
        """验证姓名不能为空"""
        if not name or not name.strip():
            raise ValueError("姓名不能为空")
        return name.strip()
    
    @validates('position')
    def validate_position(self, key, position):
        """验证职务"""
        valid_positions = ["武装部教导员", "武装部部长", "武装部干事"]
        if position and position not in valid_positions:
            raise ValueError(f"职务必须是以下之一: {', '.join(valid_positions)}")
        return position
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "id": self.id,
            "name": self.name,
            "photo": self.photo,
            "birth_date": self.birth_date,
            "position": self.position,
            "contact": self.contact,
            "start_date": self.start_date,
            "service_experience": self.service_experience,
            "training": self.training,
            "qualification": self.qualification,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
    
    def __repr__(self):
        return f"<Officer(id={self.id}, name='{self.name}', position='{self.position}')>"
