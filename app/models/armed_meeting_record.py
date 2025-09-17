"""
武装会议记录本ORM模型
"""

from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String, Text
from sqlalchemy.orm import validates

from .base import Base


class ArmedMeetingRecord(Base):
    """武装会议记录本ORM模型"""

    __tablename__ = "armed_meeting_record"

    # 主键
    id = Column(Integer, primary_key=True, autoincrement=True)

    # 序号
    serial_number = Column(Integer, nullable=True, comment="序号")

    # 基本信息
    meeting_name = Column(String(200), nullable=False, comment="会议名称")
    meeting_datetime = Column(DateTime, nullable=False, comment="日期及时间")
    location = Column(String(200), nullable=False, comment="地点")
    participants = Column(Text, nullable=False, comment="参加人员")
    host = Column(String(100), nullable=False, comment="主持人")
    recorder = Column(String(100), nullable=False, comment="记录人")
    main_content = Column(Text, nullable=True, comment="主要内容")

    # 系统字段
    created_at = Column(
        DateTime, default=datetime.now, nullable=False, comment="创建时间"
    )
    updated_at = Column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        nullable=False,
        comment="更新时间",
    )

    def to_dict(self):
        """转换为字典格式"""
        return {
            "id": self.id,
            "serial_number": self.serial_number,
            "meeting_name": self.meeting_name,
            "meeting_datetime": self.meeting_datetime,
            "location": self.location,
            "participants": self.participants,
            "host": self.host,
            "recorder": self.recorder,
            "main_content": self.main_content,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @validates("meeting_name")
    def validate_meeting_name(self, key, meeting_name):
        """验证会议名称"""
        if not meeting_name or not meeting_name.strip():
            raise ValueError("会议名称不能为空")
        if len(meeting_name.strip()) > 200:
            raise ValueError("会议名称长度不能超过200个字符")
        return meeting_name.strip()

    @validates("location")
    def validate_location(self, key, location):
        """验证地点"""
        if not location or not location.strip():
            raise ValueError("地点不能为空")
        if len(location.strip()) > 200:
            raise ValueError("地点长度不能超过200个字符")
        return location.strip()

    @validates("participants")
    def validate_participants(self, key, participants):
        """验证参加人员"""
        if not participants or not participants.strip():
            raise ValueError("参加人员不能为空")
        return participants.strip()

    @validates("host")
    def validate_host(self, key, host):
        """验证主持人"""
        if not host or not host.strip():
            raise ValueError("主持人不能为空")
        if len(host.strip()) > 100:
            raise ValueError("主持人长度不能超过100个字符")
        return host.strip()

    @validates("recorder")
    def validate_recorder(self, key, recorder):
        """验证记录人"""
        if not recorder or not recorder.strip():
            raise ValueError("记录人不能为空")
        if len(recorder.strip()) > 100:
            raise ValueError("记录人长度不能超过100个字符")
        return recorder.strip()

    def __repr__(self):
        return f"<ArmedMeetingRecord(id={self.id}, meeting_name='{self.meeting_name}', meeting_datetime='{self.meeting_datetime}')>"
