"""
民兵军事训练统计表仓储层
"""

from typing import Any, Dict, List, Optional

from app.models.militia_training_record import MilitiaTrainingRecord
from sqlalchemy import desc

from ..database import get_db_session


class MilitiaTrainingRecordRepository:
    """民兵军事训练统计表仓储类"""

    def create(self, record_data: Dict[str, Any]) -> MilitiaTrainingRecord:
        """创建记录"""
        db = get_db_session()
        try:
            record = MilitiaTrainingRecord(**record_data)
            db.add(record)
            db.commit()
            db.refresh(record)
            db.expunge(record)
            return record
        finally:
            db.close()

    def get_by_id(self, record_id: int) -> Optional[MilitiaTrainingRecord]:
        """根据ID获取记录"""
        db = get_db_session()
        try:
            record = (
                db.query(MilitiaTrainingRecord)
                .filter(MilitiaTrainingRecord.id == record_id)
                .first()
            )
            if record:
                db.expunge(record)
            return record
        finally:
            db.close()

    def get_all(self) -> List[MilitiaTrainingRecord]:
        """获取所有记录"""
        db = get_db_session()
        try:
            records = (
                db.query(MilitiaTrainingRecord)
                .order_by(desc(MilitiaTrainingRecord.training_date))
                .all()
            )
            for record in records:
                db.expunge(record)
            return records
        finally:
            db.close()

    def update(self, record_id: int, record_data: Dict[str, Any]) -> bool:
        """更新记录"""
        db = get_db_session()
        try:
            record = (
                db.query(MilitiaTrainingRecord)
                .filter(MilitiaTrainingRecord.id == record_id)
                .first()
            )
            if record:
                for key, value in record_data.items():
                    if hasattr(record, key):
                        setattr(record, key, value)
                db.commit()
                return True
            return False
        finally:
            db.close()

    def delete(self, record_id: int) -> bool:
        """删除记录"""
        db = get_db_session()
        try:
            record = (
                db.query(MilitiaTrainingRecord)
                .filter(MilitiaTrainingRecord.id == record_id)
                .first()
            )
            if record:
                db.delete(record)
                db.commit()
                return True
            return False
        finally:
            db.close()

    def delete_multiple(self, record_ids: List[int]) -> int:
        """批量删除记录"""
        db = get_db_session()
        try:
            deleted_count = (
                db.query(MilitiaTrainingRecord)
                .filter(MilitiaTrainingRecord.id.in_(record_ids))
                .delete(synchronize_session=False)
            )
            db.commit()
            return deleted_count
        finally:
            db.close()

    def search(self, criteria: Dict[str, Any]) -> List[MilitiaTrainingRecord]:
        """搜索记录"""
        db = get_db_session()
        try:
            query = db.query(MilitiaTrainingRecord)
            for key, value in criteria.items():
                if hasattr(MilitiaTrainingRecord, key) and value:
                    query = query.filter(
                        getattr(MilitiaTrainingRecord, key).ilike(f"%{value}%")
                    )

            records = query.order_by(desc(MilitiaTrainingRecord.training_date)).all()
            for record in records:
                db.expunge(record)
            return records
        finally:
            db.close()
