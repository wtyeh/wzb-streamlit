"""
基干民兵花名册ORM模型
"""

from datetime import datetime

from sqlalchemy import Boolean, Column, Date, DateTime, Integer, String, Text
from sqlalchemy.orm import validates

from .officer import Base


class Militia(Base):
    """基干民兵花名册ORM模型"""

    __tablename__ = "militia"

    # 主键
    id = Column(Integer, primary_key=True, autoincrement=True)

    # 基本信息
    name = Column(String(100), nullable=False, comment="姓名")
    photo = Column(String(255), nullable=True, comment="照片路径")
    birth_date = Column(Date, nullable=True, comment="出生年月")
    id_number = Column(String(18), nullable=True, comment="身份证号")
    gender = Column(String(10), nullable=True, comment="性别")
    political_status = Column(String(50), nullable=True, comment="政治面貌")
    education_level = Column(String(50), nullable=True, comment="文化程度")
    is_veteran = Column(Boolean, default=False, comment="是否退伍军人")
    has_military_training = Column(Boolean, default=False, comment="是否参加军事训练")
    is_professional_match = Column(Boolean, default=False, comment="是否专业对口")

    # 部职别信息
    position = Column(String(100), nullable=True, comment="部职别")
    unit = Column(String(200), nullable=True, comment="所在单位")

    # 联系方式
    contact = Column(String(200), nullable=True, comment="联系方式")
    address = Column(String(500), nullable=True, comment="家庭住址")

    # 民兵相关信息
    enlist_date = Column(Date, nullable=True, comment="入伍时间")
    service_years = Column(Integer, nullable=True, comment="服役年限")
    specialty = Column(String(200), nullable=True, comment="专业特长")
    training_record = Column(Text, nullable=True, comment="训练记录")

    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间"
    )

    def __repr__(self):
        return (
            f"<Militia(id={self.id}, name='{self.name}', position='{self.position}')>"
        )
