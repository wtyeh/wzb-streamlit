"""
民兵军事训练记录模型
"""
from datetime import date, datetime
from sqlalchemy import Column, Integer, String, Date, Float, Text, DateTime
from sqlalchemy.ext.declarative import declarative_base
from app.models.officer import Base


class TrainingRecord(Base):
    """民兵军事训练记录表"""
    __tablename__ = 'training_records'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    training_date = Column(Date, nullable=False, comment='训练日期')
    hour = Column(Integer, nullable=False, comment='训练小时')
    unit = Column(String(100), comment='参训分队')
    total_personnel = Column(Integer, comment='编制人数')
    participating_personnel = Column(Integer, comment='参训人数')
    participation_rate = Column(Float, comment='参训率(%)')
    training_content = Column(Text, comment='训练内容')
    training_location = Column(String(200), comment='训练地点')
    instructor = Column(String(50), comment='组训者')
    
    # 元数据
    created_at = Column(DateTime, default=datetime.now, comment='创建时间')
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')
    
    def __repr__(self):
        return f"<TrainingRecord(id={self.id}, date={self.training_date}, hour={self.hour}, unit='{self.unit}')>"
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'training_date': self.training_date,
            'hour': self.hour,
            'unit': self.unit or '',
            'total_personnel': self.total_personnel or 0,
            'participating_personnel': self.participating_personnel or 0,
            'participation_rate': self.participation_rate or 0.0,
            'training_content': self.training_content or '',
            'training_location': self.training_location or '',
            'instructor': self.instructor or '',
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
    
    @staticmethod
    def calculate_participation_rate(total_personnel, participating_personnel):
        """计算参训率"""
        if total_personnel and total_personnel > 0:
            return round((participating_personnel or 0) / total_personnel * 100, 1)
        return 0.0
