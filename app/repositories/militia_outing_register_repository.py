"""
民兵外出登记本仓储类
"""

from datetime import date
from typing import Any, Dict, List, Optional

from sqlalchemy import and_, asc, desc, func

from ..database import get_db_session
from ..models.militia_outing_register import MilitiaOutingRegister


class MilitiaOutingRegisterRepository:
    """民兵外出登记本仓储类"""

    def __init__(self):
        self.session = get_db_session()

    def get_all_registers(self) -> List[MilitiaOutingRegister]:
        """获取所有登记记录"""
        try:
            return (
                self.session.query(MilitiaOutingRegister)
                .order_by(desc(MilitiaOutingRegister.outing_date))
                .all()
            )
        except Exception as e:
            print(f"获取登记记录失败: {e}")
            return []

    def get_registers_by_filters(
        self,
        name_keyword: Optional[str] = None,
        outing_start_date: Optional[date] = None,
        outing_end_date: Optional[date] = None,
        return_start_date: Optional[date] = None,
        return_end_date: Optional[date] = None,
    ) -> List[MilitiaOutingRegister]:
        """根据筛选条件获取登记记录"""
        try:
            query = self.session.query(MilitiaOutingRegister)

            # 姓名模糊匹配
            if name_keyword and name_keyword.strip():
                query = query.filter(
                    MilitiaOutingRegister.name.like(f"%{name_keyword.strip()}%")
                )

            # 外出时间区间筛选
            if outing_start_date:
                query = query.filter(
                    MilitiaOutingRegister.outing_date >= outing_start_date
                )
            if outing_end_date:
                query = query.filter(
                    MilitiaOutingRegister.outing_date <= outing_end_date
                )

            # 归队时间区间筛选
            if return_start_date:
                query = query.filter(
                    MilitiaOutingRegister.actual_return_date >= return_start_date
                )
            if return_end_date:
                query = query.filter(
                    MilitiaOutingRegister.actual_return_date <= return_end_date
                )

            return query.order_by(desc(MilitiaOutingRegister.outing_date)).all()
        except Exception as e:
            print(f"筛选登记记录失败: {e}")
            return []

    def get_register_by_id(self, register_id: int) -> Optional[MilitiaOutingRegister]:
        """根据ID获取登记记录"""
        try:
            return (
                self.session.query(MilitiaOutingRegister)
                .filter(MilitiaOutingRegister.id == register_id)
                .first()
            )
        except Exception as e:
            print(f"获取登记记录失败: {e}")
            return None

    def create_register(
        self, register_data: Dict[str, Any]
    ) -> Optional[MilitiaOutingRegister]:
        """创建登记记录"""
        try:
            register = MilitiaOutingRegister(**register_data)
            self.session.add(register)
            self.session.commit()
            return register
        except Exception as e:
            self.session.rollback()
            print(f"创建登记记录失败: {e}")
            return None

    def update_register(
        self, register_id: int, update_data: Dict[str, Any]
    ) -> Optional[MilitiaOutingRegister]:
        """更新登记记录"""
        try:
            register = (
                self.session.query(MilitiaOutingRegister)
                .filter(MilitiaOutingRegister.id == register_id)
                .first()
            )
            if not register:
                return None

            for key, value in update_data.items():
                if hasattr(register, key):
                    setattr(register, key, value)

            self.session.commit()
            return register
        except Exception as e:
            self.session.rollback()
            print(f"更新登记记录失败: {e}")
            return None

    def delete_register(self, register_id: int) -> bool:
        """删除登记记录"""
        try:
            register = (
                self.session.query(MilitiaOutingRegister)
                .filter(MilitiaOutingRegister.id == register_id)
                .first()
            )
            if not register:
                return False

            self.session.delete(register)
            self.session.commit()
            return True
        except Exception as e:
            self.session.rollback()
            print(f"删除登记记录失败: {e}")
            return False

    def batch_delete_registers(self, register_ids: List[int]) -> int:
        """批量删除登记记录"""
        try:
            count = 0
            for register_id in register_ids:
                if self.delete_register(register_id):
                    count += 1
            return count
        except Exception as e:
            print(f"批量删除登记记录失败: {e}")
            return 0

    def get_available_years(self) -> List[int]:
        """获取可用的年度列表"""
        try:
            years = self.session.query(MilitiaOutingRegister.year).distinct().all()
            return sorted([year[0] for year in years if year[0]], reverse=True)
        except Exception as e:
            print(f"获取年度列表失败: {e}")
            return []

    def get_available_units(self) -> List[str]:
        """获取可用的单位列表"""
        try:
            units = (
                self.session.query(MilitiaOutingRegister.unit_filter).distinct().all()
            )
            unit_list = ["全部"] + [unit[0] for unit in units if unit[0]]
            return unit_list
        except Exception as e:
            print(f"获取单位列表失败: {e}")
            return ["全部"]

    def get_statistics(
        self, year: Optional[int] = None, unit: Optional[str] = None
    ) -> Dict[str, Any]:
        """获取登记统计信息"""
        try:
            query = self.session.query(MilitiaOutingRegister)

            if year:
                query = query.filter(MilitiaOutingRegister.year == year)

            if unit and unit != "全部":
                query = query.filter(
                    MilitiaOutingRegister.unit_filter.like(f"%{unit}%")
                )

            total_count = query.count()

            # 已归队统计
            returned_count = query.filter(
                MilitiaOutingRegister.actual_return_date.isnot(None)
            ).count()

            # 未归队统计
            not_returned_count = query.filter(
                MilitiaOutingRegister.actual_return_date.is_(None)
            ).count()

            return {
                "total_count": total_count,
                "returned_count": returned_count,
                "not_returned_count": not_returned_count,
            }
        except Exception as e:
            print(f"获取统计信息失败: {e}")
            return {
                "total_count": 0,
                "returned_count": 0,
                "not_returned_count": 0,
            }


# 创建全局实例
militia_outing_register_repository = MilitiaOutingRegisterRepository()
