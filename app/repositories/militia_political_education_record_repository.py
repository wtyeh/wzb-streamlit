"""
民兵政治教育记录本仓储类
"""

from datetime import date
from typing import List, Optional

from sqlalchemy import and_, func, or_
from sqlalchemy.orm import Session

from ..database import get_db_session
from ..models.militia_political_education_record import MilitiaPoliticalEducationRecord


class MilitiaPoliticalEducationRecordRepository:
    """民兵政治教育记录本仓储类"""

    def __init__(self):
        """初始化仓储"""
        self.session: Session = get_db_session()

    def create_record(
        self, record_data: dict
    ) -> Optional[MilitiaPoliticalEducationRecord]:
        """创建记录"""
        try:
            record = MilitiaPoliticalEducationRecord(**record_data)
            self.session.add(record)
            self.session.commit()
            self.session.refresh(record)
            return record
        except Exception as e:
            self.session.rollback()
            print(f"创建记录失败: {e}")
            return None

    def get_record_by_id(
        self, record_id: int
    ) -> Optional[MilitiaPoliticalEducationRecord]:
        """根据ID获取记录"""
        try:
            return (
                self.session.query(MilitiaPoliticalEducationRecord)
                .filter(
                    and_(
                        MilitiaPoliticalEducationRecord.id == record_id,
                        MilitiaPoliticalEducationRecord.is_deleted == False,
                    )
                )
                .first()
            )
        except Exception as e:
            print(f"获取记录失败: {e}")
            return None

    def get_all_records(self) -> List[MilitiaPoliticalEducationRecord]:
        """获取所有记录"""
        try:
            return (
                self.session.query(MilitiaPoliticalEducationRecord)
                .filter(MilitiaPoliticalEducationRecord.is_deleted == False)
                .order_by(MilitiaPoliticalEducationRecord.lesson_date.desc())
                .all()
            )
        except Exception as e:
            print(f"获取所有记录失败: {e}")
            return []

    def get_records_by_filters(
        self,
        lesson_name_keyword: Optional[str] = None,
        instructor_keyword: Optional[str] = None,
        lesson_date_start: Optional[date] = None,
        lesson_date_end: Optional[date] = None,
    ) -> List[MilitiaPoliticalEducationRecord]:
        """根据筛选条件获取记录"""
        try:
            query = self.session.query(MilitiaPoliticalEducationRecord).filter(
                MilitiaPoliticalEducationRecord.is_deleted == False
            )

            # 授课名称关键字筛选（模糊匹配）
            if lesson_name_keyword and lesson_name_keyword.strip():
                query = query.filter(
                    MilitiaPoliticalEducationRecord.lesson_name.like(
                        f"%{lesson_name_keyword.strip()}%"
                    )
                )

            # 授课人关键字筛选（模糊匹配）
            if instructor_keyword and instructor_keyword.strip():
                query = query.filter(
                    MilitiaPoliticalEducationRecord.instructor.like(
                        f"%{instructor_keyword.strip()}%"
                    )
                )

            # 授课时间区间筛选
            if lesson_date_start:
                query = query.filter(
                    MilitiaPoliticalEducationRecord.lesson_date >= lesson_date_start
                )

            if lesson_date_end:
                query = query.filter(
                    MilitiaPoliticalEducationRecord.lesson_date <= lesson_date_end
                )

            return query.order_by(
                MilitiaPoliticalEducationRecord.lesson_date.desc()
            ).all()

        except Exception as e:
            print(f"根据筛选条件获取记录失败: {e}")
            return []

    def update_record(
        self, record_id: int, update_data: dict
    ) -> Optional[MilitiaPoliticalEducationRecord]:
        """更新记录"""
        try:
            record = self.get_record_by_id(record_id)
            if record:
                for key, value in update_data.items():
                    if hasattr(record, key):
                        setattr(record, key, value)

                self.session.commit()
                self.session.refresh(record)
                return record
            return None
        except Exception as e:
            self.session.rollback()
            print(f"更新记录失败: {e}")
            return None

    def delete_record(self, record_id: int) -> bool:
        """删除记录（软删除）"""
        try:
            record = self.get_record_by_id(record_id)
            if record:
                record.is_deleted = True
                self.session.commit()
                return True
            return False
        except Exception as e:
            self.session.rollback()
            print(f"删除记录失败: {e}")
            return False

    def delete_multiple_records(self, record_ids: List[int]) -> int:
        """批量删除记录"""
        try:
            count = 0
            for record_id in record_ids:
                if self.delete_record(record_id):
                    count += 1
            return count
        except Exception as e:
            print(f"批量删除记录失败: {e}")
            return 0

    def get_instructors(self) -> List[str]:
        """获取所有授课人（用于筛选）"""
        try:
            result = (
                self.session.query(MilitiaPoliticalEducationRecord.instructor)
                .filter(MilitiaPoliticalEducationRecord.is_deleted == False)
                .distinct()
                .all()
            )
            return [row[0] for row in result if row[0]]
        except Exception as e:
            print(f"获取授课人列表失败: {e}")
            return []

    def get_participating_units(self) -> List[str]:
        """获取所有参加单位（用于筛选）"""
        try:
            result = (
                self.session.query(MilitiaPoliticalEducationRecord.participating_unit)
                .filter(MilitiaPoliticalEducationRecord.is_deleted == False)
                .distinct()
                .all()
            )
            return [row[0] for row in result if row[0]]
        except Exception as e:
            print(f"获取参加单位列表失败: {e}")
            return []


# 创建全局仓储实例
militia_political_education_record_repository = (
    MilitiaPoliticalEducationRecordRepository()
)
