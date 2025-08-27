"""
基干民兵花名册服务类
"""
from datetime import datetime
from typing import Any, Dict, List, Optional

from ..models.militia_roster import MilitiaRoster
from ..repositories.militia_roster_repository import militia_roster_repository


class MilitiaRosterService:
    """民兵花名册服务类"""
    
    def __init__(self):
        self.repository = militia_roster_repository
    
    def get_all_rosters(self) -> List[MilitiaRoster]:
        """获取所有花名册记录"""
        return self.repository.get_all_rosters()
    
    def get_rosters_by_filters(self, year: Optional[int] = None, unit: Optional[str] = None) -> List[MilitiaRoster]:
        """根据筛选条件获取花名册"""
        return self.repository.get_rosters_by_filters(year, unit)
    
    def get_roster_by_id(self, roster_id: int) -> Optional[MilitiaRoster]:
        """根据ID获取花名册记录"""
        return self.repository.get_roster_by_id(roster_id)
    
    def create_roster(self, roster_data: Dict[str, Any]) -> Optional[MilitiaRoster]:
        """创建花名册记录"""
        # 数据验证
        if not roster_data.get('militia_id_number'):
            raise ValueError("身份证号不能为空")
        
        if not roster_data.get('year'):
            roster_data['year'] = datetime.now().year
        
        # 检查是否已存在该身份证号和年度的记录
        existing = self.repository.get_roster_by_militia_id_and_year(
            roster_data['militia_id_number'], 
            roster_data['year']
        )
        if existing:
            raise ValueError(f"该身份证号在{roster_data['year']}年度已存在花名册记录")
        
        return self.repository.create_roster(roster_data)
    
    def update_roster(self, roster_id: int, update_data: Dict[str, Any]) -> Optional[MilitiaRoster]:
        """更新花名册记录"""
        # 移除不需要更新的字段
        update_data.pop('id', None)
        update_data.pop('created_at', None)
        update_data['updated_at'] = datetime.utcnow()
        
        return self.repository.update_roster(roster_id, update_data)
    
    def delete_roster(self, roster_id: int) -> bool:
        """删除花名册记录"""
        return self.repository.delete_roster(roster_id)
    
    def get_available_years(self) -> List[int]:
        """获取可用的年度列表"""
        years = self.repository.get_available_years()
        current_year = datetime.now().year
        
        # 如果没有年度数据，添加当前年度
        if not years:
            years = [current_year]
        elif current_year not in years:
            years.insert(0, current_year)
        
        return years
    
    def get_available_units(self) -> List[str]:
        """获取可用的单位列表"""
        units = self.repository.get_available_units()
        # 添加"全部"选项
        if "全部" not in units:
            units.insert(0, "全部")
        return units
    
    def get_statistics(self, year: Optional[int] = None, unit: Optional[str] = None) -> Dict[str, Any]:
        """获取花名册统计信息"""
        return self.repository.get_statistics(year, unit)
    
    def create_roster_from_militia(self, militia_id_number: str, year: int) -> Optional[MilitiaRoster]:
        """从民兵基本信息创建花名册记录"""
        try:
            # 检查是否已存在
            existing = self.repository.get_roster_by_militia_id_and_year(militia_id_number, year)
            if existing:
                return existing
            
            # 创建新的花名册记录
            roster_data = {
                'militia_id_number': militia_id_number,
                'year': year,
                'serial_number': self._get_next_serial_number(year),
                # 其他字段可以为空，后续编辑完善
            }
            
            return self.repository.create_roster(roster_data)
        except Exception as e:
            print(f"从民兵信息创建花名册记录失败: {e}")
            return None
    
    def _get_next_serial_number(self, year: int) -> int:
        """获取下一个序号"""
        try:
            rosters = self.repository.get_rosters_by_filters(year=year)
            if not rosters:
                return 1
            
            max_serial = max([r.serial_number or 0 for r in rosters])
            return max_serial + 1
        except Exception:
            return 1
    
    def batch_create_rosters_for_year(self, year: int, militia_id_numbers: List[str]) -> Dict[str, Any]:
        """批量为指定年度创建花名册记录"""
        results = {
            'success_count': 0,
            'error_count': 0,
            'errors': []
        }
        
        for militia_id_number in militia_id_numbers:
            try:
                roster = self.create_roster_from_militia(militia_id_number, year)
                if roster:
                    results['success_count'] += 1
                else:
                    results['error_count'] += 1
                    results['errors'].append(f"创建{militia_id_number}的花名册记录失败")
            except Exception as e:
                results['error_count'] += 1
                results['errors'].append(f"创建{militia_id_number}的花名册记录失败: {str(e)}")
        
        return results


# 创建全局实例
militia_roster_service = MilitiaRosterService()
