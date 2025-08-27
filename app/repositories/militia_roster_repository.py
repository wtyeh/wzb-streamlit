"""
基干民兵花名册仓储类
"""
from typing import Any, Dict, List, Optional

from sqlalchemy import and_, func, or_
from sqlalchemy.orm import Session, joinedload

from ..database_new import get_db_session
from ..models.militia import Militia
from ..models.militia_roster import MilitiaRoster


class MilitiaRosterRepository:
    """民兵花名册仓储类"""
    
    def __init__(self):
        self.session = get_db_session()
    
    def get_all_rosters(self) -> List[MilitiaRoster]:
        """获取所有花名册记录"""
        try:
            return self.session.query(MilitiaRoster).options(
                joinedload(MilitiaRoster.militia)
            ).all()
        except Exception as e:
            print(f"获取花名册记录失败: {e}")
            return []
    
    def get_rosters_by_filters(self, year: Optional[int] = None, unit: Optional[str] = None) -> List[MilitiaRoster]:
        """根据年度和单位筛选花名册"""
        try:
            query = self.session.query(MilitiaRoster).options(
                joinedload(MilitiaRoster.militia)
            )
            
            # 年度筛选
            if year:
                query = query.filter(MilitiaRoster.year == year)
            
            # 单位筛选
            if unit and unit != "全部":
                # 通过关联的militia表的unit字段筛选
                query = query.join(Militia, MilitiaRoster.militia_id_number == Militia.id_number)
                query = query.filter(Militia.unit.like(f"%{unit}%"))
            
            return query.order_by(MilitiaRoster.serial_number.asc()).all()
        except Exception as e:
            print(f"筛选花名册记录失败: {e}")
            return []
    
    def get_roster_by_id(self, roster_id: int) -> Optional[MilitiaRoster]:
        """根据ID获取花名册记录"""
        try:
            return self.session.query(MilitiaRoster).options(
                joinedload(MilitiaRoster.militia)
            ).filter(MilitiaRoster.id == roster_id).first()
        except Exception as e:
            print(f"获取花名册记录失败: {e}")
            return None
    
    def get_roster_by_militia_id_and_year(self, militia_id_number: str, year: int) -> Optional[MilitiaRoster]:
        """根据身份证号和年度获取花名册记录"""
        try:
            return self.session.query(MilitiaRoster).filter(
                and_(
                    MilitiaRoster.militia_id_number == militia_id_number,
                    MilitiaRoster.year == year
                )
            ).first()
        except Exception as e:
            print(f"获取花名册记录失败: {e}")
            return None
    
    def create_roster(self, roster_data: Dict[str, Any]) -> Optional[MilitiaRoster]:
        """创建花名册记录"""
        try:
            roster = MilitiaRoster(**roster_data)
            self.session.add(roster)
            self.session.commit()
            return roster
        except Exception as e:
            self.session.rollback()
            print(f"创建花名册记录失败: {e}")
            return None
    
    def update_roster(self, roster_id: int, update_data: Dict[str, Any]) -> Optional[MilitiaRoster]:
        """更新花名册记录"""
        try:
            roster = self.session.query(MilitiaRoster).filter(MilitiaRoster.id == roster_id).first()
            if not roster:
                return None
            
            for key, value in update_data.items():
                if hasattr(roster, key):
                    setattr(roster, key, value)
            
            self.session.commit()
            return roster
        except Exception as e:
            self.session.rollback()
            print(f"更新花名册记录失败: {e}")
            return None
    
    def delete_roster(self, roster_id: int) -> bool:
        """删除花名册记录"""
        try:
            roster = self.session.query(MilitiaRoster).filter(MilitiaRoster.id == roster_id).first()
            if not roster:
                return False
            
            self.session.delete(roster)
            self.session.commit()
            return True
        except Exception as e:
            self.session.rollback()
            print(f"删除花名册记录失败: {e}")
            return False
    
    def get_available_years(self) -> List[int]:
        """获取可用的年度列表"""
        try:
            years = self.session.query(MilitiaRoster.year).distinct().all()
            return sorted([year[0] for year in years if year[0]], reverse=True)
        except Exception as e:
            print(f"获取年度列表失败: {e}")
            return []
    
    def get_available_units(self) -> List[str]:
        """获取可用的单位列表"""
        try:
            # 从关联的militia表获取单位
            units = self.session.query(Militia.unit).distinct().all()
            return [unit[0] for unit in units if unit[0]]
        except Exception as e:
            print(f"获取单位列表失败: {e}")
            return []
    
    def get_statistics(self, year: Optional[int] = None, unit: Optional[str] = None) -> Dict[str, Any]:
        """获取花名册统计信息"""
        try:
            query = self.session.query(MilitiaRoster)
            
            if year:
                query = query.filter(MilitiaRoster.year == year)
            
            if unit and unit != "全部":
                query = query.join(Militia, MilitiaRoster.militia_id_number == Militia.id_number)
                query = query.filter(Militia.unit.like(f"%{unit}%"))
            
            total_count = query.count()
            
            # 性别统计
            gender_stats = {}
            gender_query = query.with_entities(MilitiaRoster.gender, func.count(MilitiaRoster.id))
            for gender, count in gender_query.group_by(MilitiaRoster.gender).all():
                if gender:
                    gender_stats[gender] = count
            
            # 政治面貌统计
            political_stats = {}
            political_query = query.with_entities(MilitiaRoster.political_status, func.count(MilitiaRoster.id))
            for status, count in political_query.group_by(MilitiaRoster.political_status).all():
                if status:
                    political_stats[status] = count
            
            # 文化程度统计
            education_stats = {}
            education_query = query.with_entities(MilitiaRoster.education_level, func.count(MilitiaRoster.id))
            for level, count in education_query.group_by(MilitiaRoster.education_level).all():
                if level:
                    education_stats[level] = count
            
            # 退伍军人统计
            veteran_count = query.filter(MilitiaRoster.is_veteran == True).count()
            
            # 参加军事训练统计
            training_count = query.filter(MilitiaRoster.has_military_training == True).count()
            
            # 专业对口统计
            professional_count = query.filter(MilitiaRoster.is_professional_match == True).count()
            
            return {
                'total_rosters': total_count,
                'gender_stats': gender_stats,
                'political_stats': political_stats,
                'education_stats': education_stats,
                'veteran_count': veteran_count,
                'training_count': training_count,
                'professional_count': professional_count
            }
        except Exception as e:
            print(f"获取统计信息失败: {e}")
            return {
                'total_rosters': 0,
                'gender_stats': {},
                'political_stats': {},
                'education_stats': {},
                'veteran_count': 0,
                'training_count': 0,
                'professional_count': 0
            }


# 创建全局实例
militia_roster_repository = MilitiaRosterRepository()
militia_roster_repository = MilitiaRosterRepository()
militia_roster_repository = MilitiaRosterRepository()
militia_roster_repository = MilitiaRosterRepository()
militia_roster_repository = MilitiaRosterRepository()
