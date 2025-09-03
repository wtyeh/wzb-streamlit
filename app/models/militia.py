"""
基干民兵ORM模型
"""

from datetime import date, datetime

from sqlalchemy import Boolean, Column, Date, DateTime, Integer, String, Text
from sqlalchemy.orm import validates

from .officer import Base


class Militia(Base):
    """基干民兵ORM模型"""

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

    @validates("name")
    def validate_name(self, key, name):
        """验证姓名不能为空"""
        if not name or not name.strip():
            raise ValueError("姓名不能为空")
        return name.strip()

    @validates("position")
    def validate_position(self, key, position):
        """验证部职别"""
        valid_positions = [
            "连长",
            "副连长",
            "排长",
            "副排长",
            "班长",
            "副班长",
            "战士",
            "炊事员",
            "卫生员",
            "通讯员",
            "驾驶员",
        ]
        if position and position not in valid_positions:
            raise ValueError(f"部职别必须是以下之一: {', '.join(valid_positions)}")
        return position

    @validates("id_number")
    def validate_id_number(self, key, id_number):
        """验证身份证号格式"""
        if id_number and len(id_number) not in [15, 18]:
            raise ValueError("身份证号必须是15位或18位")
        return id_number

    @validates("gender")
    def validate_gender(self, key, gender):
        """验证性别"""
        valid_genders = ["男", "女"]
        if gender and gender not in valid_genders:
            raise ValueError(f"性别必须是: {', '.join(valid_genders)}")
        return gender

    @validates("political_status")
    def validate_political_status(self, key, political_status):
        """验证政治面貌"""
        valid_statuses = [
            "中共党员",
            "中共预备党员",
            "共青团员",
            "民革党员",
            "民盟盟员",
            "民建会员",
            "民进会员",
            "农工党党员",
            "致公党党员",
            "九三学社社员",
            "台盟盟员",
            "群众",
        ]
        if political_status and political_status not in valid_statuses:
            raise ValueError(f"政治面貌必须是以下之一: {', '.join(valid_statuses)}")
        return political_status

    @validates("education_level")
    def validate_education_level(self, key, education_level):
        """验证文化程度"""
        valid_levels = ["小学", "初中", "高中", "中专", "大专", "本科", "硕士", "博士"]
        if education_level and education_level not in valid_levels:
            raise ValueError(f"文化程度必须是以下之一: {', '.join(valid_levels)}")
        return education_level

    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "id": self.id,
            "name": self.name,
            "photo": self.photo,
            "birth_date": (
                self.birth_date.strftime("%Y-%m-%d") if self.birth_date else None
            ),
            "id_number": self.id_number,
            "gender": self.gender,
            "political_status": self.political_status,
            "education_level": self.education_level,
            "is_veteran": self.is_veteran,
            "has_military_training": self.has_military_training,
            "is_professional_match": self.is_professional_match,
            "position": self.position,
            "unit": self.unit,
            "contact": self.contact,
            "address": self.address,
            "enlist_date": (
                self.enlist_date.strftime("%Y-%m-%d") if self.enlist_date else None
            ),
            "service_years": self.service_years,
            "specialty": self.specialty,
            "training_record": self.training_record,
            "created_at": (
                self.created_at.strftime("%Y-%m-%d %H:%M:%S")
                if self.created_at
                else None
            ),
            "updated_at": (
                self.updated_at.strftime("%Y-%m-%d %H:%M:%S")
                if self.updated_at
                else None
            ),
        }

    def __repr__(self):
        return (
            f"<Militia(id={self.id}, name='{self.name}', position='{self.position}')>"
        )
