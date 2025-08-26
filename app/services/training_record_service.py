"""
民兵军事训练记录服务
"""
from datetime import date, datetime, timedelta
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import sessionmaker
from sqlalchemy import desc, and_, func

from app.database_new import get_db_session
from app.models.training_record import TrainingRecord


class TrainingRecordService:
    """民兵军事训练记录服务类"""
    
    def __init__(self):
        self.session = get_db_session()
    
    def create_training_record(self, record_data: Dict[str, Any]) -> TrainingRecord:
        """创建训练记录"""
        try:
            # 计算参训率
            if record_data.get('total_personnel') and record_data.get('participating_personnel'):
                record_data['participation_rate'] = TrainingRecord.calculate_participation_rate(
                    record_data['total_personnel'], 
                    record_data['participating_personnel']
                )
            
            record = TrainingRecord(**record_data)
            self.session.add(record)
            self.session.commit()
            return record
        except Exception as e:
            self.session.rollback()
            raise Exception(f"创建训练记录失败: {str(e)}")
    
    def get_training_records(self, start_date: Optional[date] = None, end_date: Optional[date] = None) -> List[TrainingRecord]:
        """获取训练记录列表"""
        try:
            query = self.session.query(TrainingRecord)
            
            # 如果没有指定日期范围，默认显示最近7天
            if start_date is None and end_date is None:
                end_date = date.today()
                start_date = end_date - timedelta(days=7)
            elif start_date is None:
                start_date = end_date - timedelta(days=7)
            elif end_date is None:
                end_date = date.today()
            
            # 按日期范围筛选
            query = query.filter(
                and_(
                    TrainingRecord.training_date >= start_date,
                    TrainingRecord.training_date <= end_date
                )
            )
            
            # 按日期倒序，同日期内按小时正序排列
            records = query.order_by(
                desc(TrainingRecord.training_date),
                TrainingRecord.hour
            ).all()
            
            return records
        except Exception as e:
            raise Exception(f"获取训练记录失败: {str(e)}")
    
    def update_training_record(self, record_id: int, record_data: Dict[str, Any]) -> TrainingRecord:
        """更新训练记录"""
        try:
            record = self.session.query(TrainingRecord).filter_by(id=record_id).first()
            if not record:
                raise Exception("训练记录不存在")
            
            # 更新字段
            for key, value in record_data.items():
                if hasattr(record, key):
                    setattr(record, key, value)
            
            # 重新计算参训率
            if record.total_personnel and record.participating_personnel:
                record.participation_rate = TrainingRecord.calculate_participation_rate(
                    record.total_personnel, 
                    record.participating_personnel
                )
            
            record.updated_at = datetime.now()
            self.session.commit()
            return record
        except Exception as e:
            self.session.rollback()
            raise Exception(f"更新训练记录失败: {str(e)}")
    
    def delete_training_record(self, record_id: int) -> bool:
        """删除训练记录"""
        try:
            record = self.session.query(TrainingRecord).filter_by(id=record_id).first()
            if not record:
                raise Exception("训练记录不存在")
            
            self.session.delete(record)
            self.session.commit()
            return True
        except Exception as e:
            self.session.rollback()
            raise Exception(f"删除训练记录失败: {str(e)}")
    
    def get_training_record_by_id(self, record_id: int) -> Optional[TrainingRecord]:
        """根据ID获取训练记录"""
        try:
            return self.session.query(TrainingRecord).filter_by(id=record_id).first()
        except Exception as e:
            raise Exception(f"获取训练记录失败: {str(e)}")
    
    def get_statistics(self, start_date: Optional[date] = None, end_date: Optional[date] = None) -> Dict[str, Any]:
        """获取训练统计数据"""
        try:
            # 如果没有指定日期范围，默认统计最近30天
            if start_date is None and end_date is None:
                end_date = date.today()
                start_date = end_date - timedelta(days=30)
            
            query = self.session.query(TrainingRecord).filter(
                and_(
                    TrainingRecord.training_date >= start_date,
                    TrainingRecord.training_date <= end_date
                )
            )
            
            records = query.all()
            
            if not records:
                return {
                    'total_records': 0,
                    'total_training_hours': 0,
                    'total_participants': 0,
                    'average_participation_rate': 0,
                    'training_days': 0,
                    'units_stats': {},
                    'instructors_stats': {}
                }
            
            # 统计数据
            total_records = len(records)
            total_training_hours = sum(1 for r in records if r.hour)
            total_participants = sum(r.participating_personnel or 0 for r in records)
            
            # 计算平均参训率
            valid_rates = [r.participation_rate for r in records if r.participation_rate is not None]
            average_participation_rate = sum(valid_rates) / len(valid_rates) if valid_rates else 0
            
            # 训练天数
            training_days = len(set(r.training_date for r in records))
            
            # 分队统计
            units_stats = {}
            for record in records:
                if record.unit:
                    if record.unit not in units_stats:
                        units_stats[record.unit] = 0
                    units_stats[record.unit] += 1
            
            # 组训者统计
            instructors_stats = {}
            for record in records:
                if record.instructor:
                    if record.instructor not in instructors_stats:
                        instructors_stats[record.instructor] = 0
                    instructors_stats[record.instructor] += 1
            
            return {
                'total_records': total_records,
                'total_training_hours': total_training_hours,
                'total_participants': total_participants,
                'average_participation_rate': round(average_participation_rate, 1),
                'training_days': training_days,
                'units_stats': units_stats,
                'instructors_stats': instructors_stats
            }
        except Exception as e:
            raise Exception(f"获取统计数据失败: {str(e)}")


# 创建全局服务实例
training_record_service = TrainingRecordService()
