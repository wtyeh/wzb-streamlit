"""
年度参训民兵花名册业务逻辑层
"""

import os
import shutil
from datetime import date, datetime
from typing import List, Optional

from ..models.annual_training_roster import AnnualTrainingRoster
from ..repositories.annual_training_roster_repository import (
    annual_training_roster_repository,
)


class AnnualTrainingRosterService:
    """年度参训民兵花名册业务逻辑类"""

    def __init__(self):
        self.repository = annual_training_roster_repository
        # 项目根目录
        self.project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        self.photo_dir = os.path.join(self.project_root, "annual_training_photos")
        os.makedirs(self.photo_dir, exist_ok=True)

    def validate_roster_form(self, data: dict) -> list:
        """校验年度参训民兵花名册表单数据，返回错误列表"""
        errors = []
        if not data.get("name") or not str(data.get("name")).strip():
            errors.append("姓名不能为空")
        if not data.get("position") or not str(data.get("position")).strip():
            errors.append("部职别不能为空")
        if not data.get("training_unit") or not str(data.get("training_unit")).strip():
            errors.append("参训单位不能为空")
        # 可扩展更多校验规则
        return errors

    def get_all_rosters(self) -> List[AnnualTrainingRoster]:
        """获取所有年度参训民兵花名册"""
        return self.repository.get_all_rosters()

    def get_roster_by_id(self, roster_id: int) -> Optional[AnnualTrainingRoster]:
        """根据ID获取年度参训民兵花名册"""
        return self.repository.get_roster_by_id(roster_id)

    def create_roster(self, roster_data: dict) -> AnnualTrainingRoster:
        """创建年度参训民兵花名册"""
        # 处理日期字段
        processed_data = self._process_date_fields(roster_data)

        # 自动计算训练天数
        if processed_data.get("training_start_date") and processed_data.get(
            "training_end_date"
        ):
            start_date = processed_data["training_start_date"]
            end_date = processed_data["training_end_date"]
            if isinstance(start_date, str):
                start_date = datetime.strptime(start_date, "%Y-%m-%d").date()
            if isinstance(end_date, str):
                end_date = datetime.strptime(end_date, "%Y-%m-%d").date()

            training_days = (end_date - start_date).days + 1
            processed_data["training_days"] = training_days

        # 设置年度和单位筛选字段
        if "training_year" in processed_data:
            processed_data["year"] = processed_data["training_year"]
        if "training_unit" in processed_data:
            processed_data["unit_filter"] = processed_data["training_unit"]

        return self.repository.create_roster(processed_data)

    def update_roster(self, roster_id: int, roster_data: dict) -> bool:
        """更新年度参训民兵花名册"""
        # 处理日期字段
        processed_data = self._process_date_fields(roster_data)

        # 自动计算训练天数
        if processed_data.get("training_start_date") and processed_data.get(
            "training_end_date"
        ):
            start_date = processed_data["training_start_date"]
            end_date = processed_data["training_end_date"]
            if isinstance(start_date, str):
                start_date = datetime.strptime(start_date, "%Y-%m-%d").date()
            if isinstance(end_date, str):
                end_date = datetime.strptime(end_date, "%Y-%m-%d").date()

            training_days = (end_date - start_date).days + 1
            processed_data["training_days"] = training_days

        # 设置年度和单位筛选字段
        if "training_year" in processed_data:
            processed_data["year"] = processed_data["training_year"]
        if "training_unit" in processed_data:
            processed_data["unit_filter"] = processed_data["training_unit"]

        return self.repository.update_roster(roster_id, processed_data)

    def delete_roster(self, roster_id: int) -> bool:
        """删除年度参训民兵花名册，删除照片文件（用绝对路径），photo 字段只用相对路径"""
        roster = self.get_roster_by_id(roster_id)
        if roster and getattr(roster, "photo", None):
            abs_photo_path = os.path.join(self.project_root, roster.photo)
            try:
                if os.path.exists(abs_photo_path):
                    os.remove(abs_photo_path)
            except Exception as e:
                print(f"删除照片文件失败: {e}")
        return self.repository.delete_roster(roster_id)

    def get_rosters_by_filters(
        self, year: Optional[int] = None, unit: Optional[str] = None
    ) -> List[AnnualTrainingRoster]:
        """根据年度和单位筛选年度参训民兵花名册"""
        return self.repository.get_rosters_by_filters(year, unit)

    def get_available_years(self) -> List[str]:
        """获取可用的训练年度列表"""
        return self.repository.get_available_years()

    def get_available_units(self) -> List[str]:
        """获取可用的参训单位列表"""
        return self.repository.get_available_units()

    def delete_multiple_rosters(self, roster_ids: List[int]) -> int:
        """批量删除年度参训民兵花名册，同时删除对应照片文件（用绝对路径）"""
        for roster_id in roster_ids:
            roster = self.get_roster_by_id(roster_id)
            if roster and getattr(roster, "photo", None):
                abs_photo_path = os.path.join(self.project_root, roster.photo)
                try:
                    if os.path.exists(abs_photo_path):
                        os.remove(abs_photo_path)
                except Exception as e:
                    print(f"删除照片文件失败: {e}")
        return self.repository.batch_delete_rosters(roster_ids)

    def save_uploaded_photo(self, uploaded_file, roster_id: int) -> Optional[str]:
        """保存上传的照片文件，返回 annual_training_photos/xxx.jpg 形式的相对路径，文件操作用绝对路径"""
        try:
            file_extension = uploaded_file.name.split(".")[-1].lower()
            filename = f"annual_training_roster_{roster_id}.{file_extension}"
            abs_file_path = os.path.join(self.photo_dir, filename)
            with open(abs_file_path, "wb") as f:
                f.write(uploaded_file.read())
            rel_path = os.path.relpath(abs_file_path, self.project_root).replace(
                "\\", "/"
            )
            return rel_path
        except Exception as e:
            print(f"保存照片失败: {e}")
            return None

    def get_statistics(self) -> dict:
        """获取年度参训民兵花名册统计信息"""
        return self.repository.get_statistics()

    def _process_date_fields(self, data: dict) -> dict:
        """处理日期字段"""
        processed_data = data.copy()

        # 处理出生日期
        if "birth_date" in processed_data and processed_data["birth_date"]:
            birth_date = processed_data["birth_date"]
            if isinstance(birth_date, str):
                try:
                    processed_data["birth_date"] = datetime.strptime(
                        birth_date, "%Y-%m-%d"
                    ).date()
                except ValueError:
                    processed_data["birth_date"] = None
            elif isinstance(birth_date, date):
                processed_data["birth_date"] = birth_date

        # 处理训练开始日期
        if (
            "training_start_date" in processed_data
            and processed_data["training_start_date"]
        ):
            training_start_date = processed_data["training_start_date"]
            if isinstance(training_start_date, str):
                try:
                    processed_data["training_start_date"] = datetime.strptime(
                        training_start_date, "%Y-%m-%d"
                    ).date()
                except ValueError:
                    processed_data["training_start_date"] = None
            elif isinstance(training_start_date, date):
                processed_data["training_start_date"] = training_start_date

        # 处理训练结束日期
        if (
            "training_end_date" in processed_data
            and processed_data["training_end_date"]
        ):
            training_end_date = processed_data["training_end_date"]
            if isinstance(training_end_date, str):
                try:
                    processed_data["training_end_date"] = datetime.strptime(
                        training_end_date, "%Y-%m-%d"
                    ).date()
                except ValueError:
                    processed_data["training_end_date"] = None
            elif isinstance(training_end_date, date):
                processed_data["training_end_date"] = training_end_date

        return processed_data


# 创建全局实例
annual_training_roster_service = AnnualTrainingRosterService()
