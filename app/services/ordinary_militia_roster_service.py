"""
普通民兵花名册服务层
"""

import os
from datetime import date, datetime
from typing import Any, Dict, List, Optional

from ..models.ordinary_militia_roster import OrdinaryMilitiaRoster
from ..repositories.ordinary_militia_roster_repository import (
    ordinary_militia_roster_repository,
)


class OrdinaryMilitiaRosterService:
    def get_available_political_statuses(self) -> List[str]:
        """获取所有可用的政治面貌（去重且非空）"""
        return self.repository.get_available_political_statuses()
    """普通民兵花名册服务类"""

    def __init__(self):
        self.repository = ordinary_militia_roster_repository

    def create_roster(self, roster_data: Dict[str, Any]) -> OrdinaryMilitiaRoster:
        """创建普通民兵花名册记录"""
        # 设置默认填报时间
        if "fill_date" not in roster_data or not roster_data["fill_date"]:
            roster_data["fill_date"] = datetime.now().date()

        # 设置序号
        if "serial_number" not in roster_data or not roster_data["serial_number"]:
            roster_data["serial_number"] = self.repository.get_next_serial_number(
                roster_data.get("county"),
                roster_data.get("town"),
                roster_data.get("village"),
            )

        # 处理日期字段
        if isinstance(roster_data.get("birth_date"), str):
            try:
                roster_data["birth_date"] = datetime.strptime(
                    roster_data["birth_date"], "%Y-%m-%d"
                ).date()
            except ValueError:
                roster_data["birth_date"] = None

        if isinstance(roster_data.get("discharge_date"), str):
            try:
                roster_data["discharge_date"] = datetime.strptime(
                    roster_data["discharge_date"], "%Y-%m-%d"
                ).date()
            except ValueError:
                roster_data["discharge_date"] = None

        if isinstance(roster_data.get("committee_term_start"), str):
            try:
                roster_data["committee_term_start"] = datetime.strptime(
                    roster_data["committee_term_start"], "%Y-%m-%d"
                ).date()
            except ValueError:
                roster_data["committee_term_start"] = None

        if isinstance(roster_data.get("committee_term_end"), str):
            try:
                roster_data["committee_term_end"] = datetime.strptime(
                    roster_data["committee_term_end"], "%Y-%m-%d"
                ).date()
            except ValueError:
                roster_data["committee_term_end"] = None

        if isinstance(roster_data.get("fill_date"), str):
            try:
                roster_data["fill_date"] = datetime.strptime(
                    roster_data["fill_date"], "%Y-%m-%d"
                ).date()
            except ValueError:
                roster_data["fill_date"] = datetime.now().date()

        return self.repository.create(roster_data)

    def get_roster_by_id(self, roster_id: int) -> Optional[OrdinaryMilitiaRoster]:
        """根据ID获取花名册记录"""
        return self.repository.get_by_id(roster_id)

    def get_all_rosters(self) -> List[OrdinaryMilitiaRoster]:
        """获取所有花名册记录"""
        return self.repository.get_all()

    def get_rosters_by_filters(
        self,
        county: Optional[str] = None,
        town: Optional[str] = None,
        village: Optional[str] = None,
        fill_date_start: Optional[date] = None,
        fill_date_end: Optional[date] = None,
    ) -> List[OrdinaryMilitiaRoster]:
        """根据筛选条件获取花名册记录"""
        # 清理空字符串参数
        county = county.strip() if county and county.strip() else None
        town = town.strip() if town and town.strip() else None
        village = village.strip() if village and village.strip() else None

        return self.repository.get_rosters_by_filters(
            county, town, village, fill_date_start, fill_date_end
        )

    def update_roster(
        self, roster_id: int, roster_data: Dict[str, Any]
    ) -> Optional[OrdinaryMilitiaRoster]:
        """更新花名册记录"""
        # 处理日期字段
        if isinstance(roster_data.get("birth_date"), str):
            try:
                roster_data["birth_date"] = datetime.strptime(
                    roster_data["birth_date"], "%Y-%m-%d"
                ).date()
            except ValueError:
                roster_data["birth_date"] = None

        if isinstance(roster_data.get("discharge_date"), str):
            try:
                roster_data["discharge_date"] = datetime.strptime(
                    roster_data["discharge_date"], "%Y-%m-%d"
                ).date()
            except ValueError:
                roster_data["discharge_date"] = None

        if isinstance(roster_data.get("committee_term_start"), str):
            try:
                roster_data["committee_term_start"] = datetime.strptime(
                    roster_data["committee_term_start"], "%Y-%m-%d"
                ).date()
            except ValueError:
                roster_data["committee_term_start"] = None

        if isinstance(roster_data.get("committee_term_end"), str):
            try:
                roster_data["committee_term_end"] = datetime.strptime(
                    roster_data["committee_term_end"], "%Y-%m-%d"
                ).date()
            except ValueError:
                roster_data["committee_term_end"] = None

        if isinstance(roster_data.get("fill_date"), str):
            try:
                roster_data["fill_date"] = datetime.strptime(
                    roster_data["fill_date"], "%Y-%m-%d"
                ).date()
            except ValueError:
                pass  # 保持原值

        return self.repository.update(roster_id, roster_data)

    def delete_roster(self, roster_id: int) -> bool:
        """删除花名册记录"""
        return self.repository.delete(roster_id)

    def delete_multiple_rosters(self, roster_ids: List[int]) -> int:
        """批量删除花名册记录，同时删除对应照片文件（用绝对路径）"""
        if not roster_ids:
            return 0
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        for roster_id in roster_ids:
            roster = self.get_roster_by_id(roster_id)
            if roster and getattr(roster, "photo", None):
                abs_photo_path = os.path.join(project_root, roster.photo)
                try:
                    if os.path.exists(abs_photo_path):
                        os.remove(abs_photo_path)
                except Exception:
                    pass  # 忽略文件删除错误
        return self.repository.delete_multiple(roster_ids)

    def get_counties(self) -> List[str]:
        """获取所有县区列表"""
        return self.repository.get_counties()

    def get_towns(self, county: Optional[str] = None) -> List[str]:
        """获取镇街道列表"""
        return self.repository.get_towns(county)

    def get_villages(
        self, county: Optional[str] = None, town: Optional[str] = None
    ) -> List[str]:
        """获取村社区列表"""
        return self.repository.get_villages(county, town)

    def get_fill_dates(self) -> List[date]:
        """获取所有填报时间列表"""
        return self.repository.get_fill_dates()

    def get_statistics(
        self,
        county: Optional[str] = None,
        town: Optional[str] = None,
        village: Optional[str] = None,
    ) -> Dict[str, Any]:
        """获取统计信息"""
        stats = self.repository.get_statistics(county, town, village)

        return {
            "total_rosters": stats.get("total", 0),
            "veteran_count": stats.get("veterans", 0),
            "committee_count": stats.get("committee_members", 0),
            "has_photo_count": 0,  # 暂时设为0，后续可以添加照片统计
            "location_stats": (
                self._get_location_stats()
                if not county and not town and not village
                else {}
            ),
        }

    def _get_location_stats(self) -> Dict[str, int]:
        """获取地区分布统计"""
        # 获取所有记录
        rosters = self.repository.get_all()
        location_stats = {}

        for roster in rosters:
            location_key = (
                f"{roster.county or ''}{roster.town or ''}{roster.village or ''}"
            )
            if location_key:
                location_stats[location_key] = location_stats.get(location_key, 0) + 1

        return location_stats

    def save_uploaded_photo(self, uploaded_file, roster_id: int) -> str:
        """保存上传的照片文件，返回 uploads/ordinary_militia_roster/xxx.jpg 形式的相对路径，文件操作用绝对路径"""
        if uploaded_file is None:
            return None
        try:
            # 项目根目录
            project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            upload_dir = os.path.join(
                project_root, "uploads", "ordinary_militia_roster"
            )
            os.makedirs(upload_dir, exist_ok=True)
            file_extension = uploaded_file.name.split(".")[-1].lower()
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = (
                f"ordinary_militia_roster_{roster_id}_{timestamp}.{file_extension}"
            )
            abs_file_path = os.path.join(upload_dir, filename)
            with open(abs_file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            rel_path = os.path.relpath(abs_file_path, project_root).replace("\\", "/")
            return rel_path
        except Exception as e:
            print(f"保存照片失败: {str(e)}")
            return None

    def delete_roster(self, roster_id: int) -> bool:
        """删除花名册记录，删除照片文件（用绝对路径），photo 字段只用相对路径"""
        roster = self.get_roster_by_id(roster_id)
        if roster and getattr(roster, "photo", None):
            project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            abs_photo_path = os.path.join(project_root, roster.photo)
            try:
                if os.path.exists(abs_photo_path):
                    os.remove(abs_photo_path)
            except Exception:
                pass  # 忽略文件删除错误
        return self.repository.delete(roster_id)

    def get_roster_title(
        self,
        county: Optional[str] = None,
        town: Optional[str] = None,
        village: Optional[str] = None,
    ) -> str:
        """获取花名册标题"""
        title_parts = []

        if county:
            title_parts.append(county)
        if town:
            title_parts.append(town)
        if village:
            title_parts.append(village)

        if title_parts:
            title = "".join(title_parts) + "普通民兵花名册"
        else:
            title = "普通民兵花名册"

        # 获取统计信息
        stats = self.get_statistics(county, town, village)
        total_count = stats.get("total_rosters", 0)

        return f"{title}（共{total_count}人）"


# 创建全局实例
ordinary_militia_roster_service = OrdinaryMilitiaRosterService()
