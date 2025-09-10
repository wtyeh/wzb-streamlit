"""
民兵政治教育记录本模型
"""

from datetime import date, datetime
from typing import Optional

from sqlalchemy import Boolean, Date, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from ..database import Base


class MilitiaPoliticalEducationRecord(Base):
    """民兵政治教育记录本模型"""

    __tablename__ = "militia_political_education_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    # 基本信息
    lesson_name: Mapped[str] = mapped_column(
        String(200), nullable=False, comment="授课名称"
    )
    instructor: Mapped[str] = mapped_column(
        String(100), nullable=False, comment="授课人"
    )
    lesson_date: Mapped[date] = mapped_column(Date, nullable=False, comment="授课时间")
    lesson_location: Mapped[str] = mapped_column(
        String(200), nullable=False, comment="授课地点"
    )
    participating_unit: Mapped[str] = mapped_column(
        String(200), nullable=False, comment="参加单位"
    )
    participant_count: Mapped[int] = mapped_column(
        Integer, nullable=False, comment="参加人数"
    )
    main_content: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True, comment="主要内容"
    )

    # 管理字段
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.now, comment="创建时间"
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.now,
        onupdate=datetime.now,
        comment="更新时间",
    )
    is_deleted: Mapped[bool] = mapped_column(
        Boolean, default=False, comment="是否已删除"
    )
    remarks: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="备注")

    def __repr__(self):
        return f"<MilitiaPoliticalEducationRecord(id={self.id}, lesson_name='{self.lesson_name}', instructor='{self.instructor}', lesson_date='{self.lesson_date}')>"
