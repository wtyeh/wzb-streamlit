"""
民兵干部花名册服务层
"""

import os
from datetime import date, datetime
from typing import Any, Dict, List, Optional

from ..models.militia_officer_roster import MilitiaOfficerRoster
from ..repositories.militia_officer_roster_repository import (
    militia_officer_roster_repository,
)


class MilitiaOfficerRosterService:

    def get_available_political_statuses(self) -> List[str]:
        """获取所有已存在的政治面貌（去重，排序，带'全部'）"""
        rosters = self.get_all_rosters()
        statuses = set()
        for r in rosters:
            if r.political_status and r.political_status.strip():
                statuses.add(r.political_status.strip())
        result = sorted(statuses)
        return ["全部"] + result
    """民兵干部花名册服务类"""

    def get_available_education_levels(self) -> List[str]:
        """获取所有已存在的文化程度（去重，排序，带'全部'）"""
        rosters = self.get_all_rosters()
        levels = set()
        for r in rosters:
            if r.education_level and r.education_level.strip():
                levels.add(r.education_level.strip())
        result = sorted(levels)
        return ["全部"] + result

    def __init__(self):
        self.repository = militia_officer_roster_repository

    def create_roster(self, roster_data: Dict[str, Any]) -> MilitiaOfficerRoster:
        """创建民兵干部花名册记录"""
        # 设置默认年度
        if "year" not in roster_data or not roster_data["year"]:
            roster_data["year"] = datetime.now().year

        # 设置序号
        if "serial_number" not in roster_data or not roster_data["serial_number"]:
            roster_data["serial_number"] = self.repository.get_next_serial_number(
                roster_data.get("year")
            )

        # 处理日期字段
        if isinstance(roster_data.get("birth_date"), str):
            try:
                roster_data["birth_date"] = datetime.strptime(
                    roster_data["birth_date"], "%Y-%m-%d"
                ).date()
            except ValueError:
                roster_data["birth_date"] = None

        return self.repository.create(roster_data)

    def get_roster_by_id(self, roster_id: int) -> Optional[MilitiaOfficerRoster]:
        """根据ID获取花名册记录"""
        return self.repository.get_by_id(roster_id)

    def get_all_rosters(self) -> List[MilitiaOfficerRoster]:
        """获取所有花名册记录"""
        return self.repository.get_all()

    def update_roster(
        self, roster_id: int, update_data: Dict[str, Any]
    ) -> Optional[MilitiaOfficerRoster]:
        """更新花名册记录"""
        # 处理日期字段
        if isinstance(update_data.get("birth_date"), str):
            try:
                update_data["birth_date"] = datetime.strptime(
                    update_data["birth_date"], "%Y-%m-%d"
                ).date()
            except ValueError:
                update_data["birth_date"] = None

        return self.repository.update(roster_id, update_data)

    def delete_roster(self, roster_id: int) -> bool:
        """删除花名册记录，照片删除用绝对路径，photo 字段只用相对路径"""
        roster = self.get_roster_by_id(roster_id)
        if roster and roster.photo:
            abs_photo_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                roster.photo,
            )
            try:
                if os.path.exists(abs_photo_path):
                    os.remove(abs_photo_path)
            except Exception:
                pass  # 忽略文件删除错误
        return self.repository.delete(roster_id)

    def get_rosters_by_filters(
        self, year: Optional[int] = None, unit: Optional[str] = None, political_status: Optional[str] = None, education_level: Optional[str] = None
    ) -> List[MilitiaOfficerRoster]:
        """根据筛选条件获取花名册记录"""
        if unit == "全部":
            unit = None
        if political_status == "全部":
            political_status = None
        if education_level == "全部":
            education_level = None
        return self.repository.get_by_filters(year, unit, political_status, education_level)

    def get_available_years(self) -> List[int]:
        """获取可用年度列表"""
        return self.repository.get_available_years()

    def get_available_units(self) -> List[str]:
        """获取可用单位列表"""
        return self.repository.get_available_units()

    def get_statistics(
        self, year: Optional[int] = None, unit: Optional[str] = None
    ) -> Dict[str, Any]:
        """获取统计信息"""
        if unit == "全部":
            unit = None
        return self.repository.get_statistics(year, unit)

    def batch_create_rosters_from_data(
        self, rosters_data: List[Dict[str, Any]]
    ) -> List[MilitiaOfficerRoster]:
        """批量创建花名册记录"""
        created_rosters = []
        for roster_data in rosters_data:
            try:
                roster = self.create_roster(roster_data)
                created_rosters.append(roster)
            except Exception as e:
                # 记录错误但继续处理其他记录
                print(f"创建花名册记录失败: {e}")
                continue
        return created_rosters

    def clear_rosters_by_filters(
        self, year: Optional[int] = None, unit: Optional[str] = None
    ) -> int:
        """清空符合条件的花名册记录"""
        if unit == "全部":
            unit = None
        return self.repository.batch_delete_by_filters(year, unit)

    def export_to_dict_list(
        self, year: Optional[int] = None, unit: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """导出为字典列表（用于Excel导出）"""
        rosters = self.get_rosters_by_filters(year, unit)

        export_data = []
        for i, roster in enumerate(rosters, 1):
            data = {
                "序号": roster.serial_number or i,
                "姓名": roster.name or "",
                "担任民兵干部职别": roster.position or "",
                "性别": roster.gender or "",
                "出生年月": (
                    roster.birth_date.strftime("%Y-%m-%d") if roster.birth_date else ""
                ),
                "民族": roster.ethnicity or "",
                "政治面貌": roster.political_status or "",
                "文化程度": roster.education_level or "",
                "工作单位及职别": f"{roster.work_unit or ''} {roster.work_position or ''}".strip(),
                "家庭住址": roster.address or "",
                "联系电话": roster.contact_phone or "",
                "身份证号": roster.id_number or "",
                "电子邮箱": roster.email or "",
                "紧急联系人": roster.emergency_contact or "",
                "紧急联系电话": roster.emergency_phone or "",
                "备注": roster.remarks or "",
            }
            export_data.append(data)

        return export_data

    def save_photo(self, photo_file, roster_id: int) -> str:
        """保存照片文件，返回 uploads/militia_officer_roster/xxx.jpg 形式的相对路径，文件操作用绝对路径"""
        # 项目根目录
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        upload_dir = os.path.join(project_root, "uploads", "militia_officer_roster")
        os.makedirs(upload_dir, exist_ok=True)
        file_extension = os.path.splitext(photo_file.name)[1]
        filename = f"roster_{roster_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}{file_extension}"
        abs_file_path = os.path.join(upload_dir, filename)
        with open(abs_file_path, "wb") as f:
            f.write(photo_file.getbuffer())
        # 返回相对路径（相对于项目根目录）
        rel_path = os.path.relpath(abs_file_path, project_root).replace("\\", "/")
        return rel_path

    def save_uploaded_photo(self, uploaded_file, identifier: str = None) -> str:
        """保存上传的照片文件，返回 uploads/militia_officer_roster/xxx.jpg 形式的相对路径，文件操作用绝对路径"""
        if not uploaded_file:
            raise ValueError("未提供文件")
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        upload_dir = os.path.join(project_root, "uploads", "militia_officer_roster")
        os.makedirs(upload_dir, exist_ok=True)
        file_extension = uploaded_file.name.split(".")[-1].lower()
        if file_extension not in ["jpg", "jpeg", "png"]:
            raise ValueError("只支持 JPG、JPEG、PNG 格式的图片")
        if identifier:
            filename = f"{identifier}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{file_extension}"
        else:
            filename = f"militia_officer_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{file_extension}"
        abs_file_path = os.path.join(upload_dir, filename)
        with open(abs_file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        rel_path = os.path.relpath(abs_file_path, project_root).replace("\\", "/")
        return rel_path


# 创建全局实例
militia_officer_roster_service = MilitiaOfficerRosterService()
# 创建全局实例
militia_officer_roster_service = MilitiaOfficerRosterService()
