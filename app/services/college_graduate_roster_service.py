"""
适龄大学毕业生兵员潜力摸排花名册业务逻辑层
"""

import os
from datetime import datetime
from typing import List, Optional

from ..models.college_graduate_roster import CollegeGraduateRoster
from ..repositories.college_graduate_roster_repository import (
    college_graduate_roster_repository,
)


class CollegeGraduateRosterService:
    """适龄大学毕业生兵员潜力摸排花名册业务逻辑层"""

    def __init__(self):
        self.repository = college_graduate_roster_repository

    def create_roster(self, roster_data: dict) -> bool:
        """创建新的摸排花名册记录"""
        try:
            # 数据预处理
            if "name" in roster_data:
                roster_data["name"] = roster_data["name"].strip()

            if "id_number" in roster_data:
                roster_data["id_number"] = roster_data["id_number"].strip()

            # 设置创建时间
            roster_data["created_at"] = datetime.utcnow()
            roster_data["updated_at"] = datetime.utcnow()

            roster = self.repository.create(roster_data)
            return roster is not None
        except Exception as e:
            print(f"创建摸排花名册记录失败: {e}")
            return False

    def get_roster_by_id(self, roster_id: int) -> Optional[CollegeGraduateRoster]:
        """根据ID获取摸排花名册记录"""
        return self.repository.get_by_id(roster_id)

    def get_all_rosters(self) -> List[CollegeGraduateRoster]:
        """获取所有摸排花名册记录"""
        return self.repository.get_all()

    def get_rosters_by_filters(
        self,
        county: Optional[str] = None,
        town: Optional[str] = None,
        year: Optional[int] = None,
        month: Optional[int] = None,
    ) -> List[CollegeGraduateRoster]:
        """根据筛选条件获取摸排花名册记录"""
        # 处理筛选条件
        if county == "全部":
            county = None
        if town == "全部":
            town = None
        if year == 0:
            year = None
        if month == 0:
            month = None

        return self.repository.get_by_filters(county, town, year, month)

    def update_roster(self, roster_id: int, roster_data: dict) -> bool:
        """更新摸排花名册记录"""
        try:
            # 数据预处理
            if "name" in roster_data:
                roster_data["name"] = roster_data["name"].strip()

            if "id_number" in roster_data:
                roster_data["id_number"] = roster_data["id_number"].strip()

            # 设置更新时间
            roster_data["updated_at"] = datetime.utcnow()

            return self.repository.update(roster_id, roster_data)
        except Exception as e:
            print(f"更新摸排花名册记录失败: {e}")
            return False

    def delete_roster(self, roster_id: int) -> bool:
        """删除摸排花名册记录"""
        return self.repository.delete(roster_id)

    def get_available_counties(self) -> List[str]:
        """获取所有可用的县"""
        return self.repository.get_available_counties()

    def get_available_towns(self, county: Optional[str] = None) -> List[str]:
        """获取指定县的所有可用镇"""
        return self.repository.get_available_towns(county)

    def get_available_years(self) -> List[int]:
        """获取所有可用的年度"""
        return self.repository.get_available_years()

    def get_available_months(self) -> List[int]:
        """获取所有可用的月份"""
        return self.repository.get_available_months()

    def count_rosters_by_filters(
        self,
        county: Optional[str] = None,
        town: Optional[str] = None,
        year: Optional[int] = None,
        month: Optional[int] = None,
    ) -> int:
        """根据筛选条件统计记录数量"""
        # 处理筛选条件
        if county == "全部":
            county = None
        if town == "全部":
            town = None
        if year == 0:
            year = None
        if month == 0:
            month = None

        return self.repository.count_by_filters(county, town, year, month)

    def save_uploaded_photo(self, uploaded_file, filename_prefix: str) -> str:
        """保存上传的照片文件"""
        try:
            # 创建上传目录
            upload_dir = "uploads/college_graduate_roster"
            os.makedirs(upload_dir, exist_ok=True)

            # 生成文件名
            file_extension = uploaded_file.name.split(".")[-1]
            filename = f"{filename_prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{file_extension}"
            file_path = os.path.join(upload_dir, filename)

            # 保存文件
            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())

            return file_path
        except Exception as e:
            print(f"保存照片文件失败: {e}")
            return ""

    def validate_roster_data(self, roster_data: dict) -> List[str]:
        """验证摸排花名册数据"""
        errors = []

        # 验证必填字段
        if not roster_data.get("name") or not roster_data.get("name").strip():
            errors.append("姓名不能为空")

        if not roster_data.get("id_number") or not roster_data.get("id_number").strip():
            errors.append("身份证号不能为空")
        elif len(roster_data.get("id_number", "").strip()) != 18:
            errors.append("身份证号必须是18位")

        # 验证年度
        year = roster_data.get("year")
        if year and (year < 2000 or year > 2100):
            errors.append("年度必须在2000-2100之间")

        # 验证月份
        month = roster_data.get("month")
        if month and (month < 1 or month > 12):
            errors.append("月份必须在1-12之间")

        return errors

    def get_title_by_filters(
        self, county: Optional[str] = None, town: Optional[str] = None
    ) -> str:
        """根据筛选条件生成标题"""
        base_title = "辖区适龄大学毕业生兵员潜力摸排花名册"

        if town and town != "全部":
            return f"{town}{base_title}"
        elif county and county != "全部":
            return f"{county}{base_title}"
        else:
            return base_title


# 创建全局实例
college_graduate_roster_service = CollegeGraduateRosterService()
# 创建全局实例
college_graduate_roster_service = CollegeGraduateRosterService()
