"""
应征入伍人员花名册服务层
"""

import os
from datetime import date, datetime
from typing import List, Optional

from ..models.enlistment_roster import EnlistmentRoster
from ..repositories.enlistment_roster_repository import enlistment_roster_repository


class EnlistmentRosterService:
    """应征入伍人员花名册服务层"""

    def __init__(self):
        self.repository = enlistment_roster_repository

    def get_all_rosters(self) -> List[EnlistmentRoster]:
        """获取所有应征入伍人员记录"""
        return self.repository.get_all()

    def get_roster_by_id(self, roster_id: int) -> Optional[EnlistmentRoster]:
        """根据ID获取应征入伍人员记录"""
        return self.repository.get_by_id(roster_id)

    def create_roster(self, roster_data: dict) -> EnlistmentRoster:
        """创建应征入伍人员记录"""
        # 数据预处理
        processed_data = self._preprocess_roster_data(roster_data)
        return self.repository.create(processed_data)

    def update_roster(
        self, roster_id: int, roster_data: dict
    ) -> Optional[EnlistmentRoster]:
        """更新应征入伍人员记录"""
        # 数据预处理
        processed_data = self._preprocess_roster_data(roster_data)
        return self.repository.update(roster_id, processed_data)

    def delete_roster(self, roster_id: int) -> bool:
        """删除应征入伍人员记录，删除照片文件（用绝对路径），photo 字段只用相对路径"""
        roster = self.get_roster_by_id(roster_id)
        if roster and getattr(roster, "photo", None):
            project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            abs_photo_path = os.path.join(project_root, roster.photo)
            try:
                if os.path.exists(abs_photo_path):
                    os.remove(abs_photo_path)
            except Exception:
                pass  # 文件删除失败不影响数据库删除
        return self.repository.delete(roster_id)

    def delete_rosters(self, roster_ids: List[int]) -> int:
        """批量删除应征入伍人员记录，同时删除对应照片文件（用绝对路径）"""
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
                    pass
        return self.repository.delete_many(roster_ids)

    def get_counties(self) -> List[str]:
        """获取所有县（区）"""
        return self.repository.get_counties()

    def get_towns(self, county: str = None) -> List[str]:
        """获取镇（街道）列表"""
        return self.repository.get_towns(county)

    def get_villages(self, county: str = None, town: str = None) -> List[str]:
        """获取村（社区）列表"""
        return self.repository.get_villages(county, town)

    def get_years(self) -> List[int]:
        """获取登记年度列表"""
        return self.repository.get_years()

    def get_months(self) -> List[int]:
        """获取填报月份列表"""
        return self.repository.get_months()

    def filter_rosters(
        self,
        county: str = None,
        town: str = None,
        village: str = None,
        register_year: int = None,
        fill_date_start: date = None,
        fill_date_end: date = None,
        name: str = None,
    ) -> List[EnlistmentRoster]:
        """根据条件筛选应征入伍人员"""
        return self.repository.filter_rosters(
            county=county,
            town=town,
            village=village,
            register_year=register_year,
            fill_date_start=fill_date_start,
            fill_date_end=fill_date_end,
            name=name,
        )

    def get_statistics(self) -> dict:
        """获取统计信息"""
        return self.repository.get_statistics()

    def check_duplicate_id_number(self, id_number: str, exclude_id: int = None) -> bool:
        """检查身份证号是否重复"""
        return self.repository.check_duplicate_id_number(id_number, exclude_id)

    def save_photo(self, uploaded_file, roster_name: str) -> str:
        """保存上传的照片文件，返回 uploads/enlistment_roster/xxx.jpg 形式的相对路径，文件操作用绝对路径"""
        if not uploaded_file:
            return None
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        upload_dir = os.path.join(project_root, "uploads", "enlistment_roster")
        os.makedirs(upload_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_extension = uploaded_file.name.split(".")[-1].lower()
        filename = f"{roster_name}_{timestamp}.{file_extension}"
        abs_file_path = os.path.join(upload_dir, filename)
        with open(abs_file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        rel_path = os.path.relpath(abs_file_path, project_root).replace("\\", "/")
        return rel_path

    def get_roster_title(
        self, county: str = "", town: str = "", village: str = ""
    ) -> str:
        """根据筛选条件生成标题"""
        title_parts = []

        if county:
            title_parts.append(county)
        if town:
            title_parts.append(town)
        if village:
            title_parts.append(village)

        if title_parts:
            return f"{''.join(title_parts)}应征入伍人员花名册"
        else:
            return "应征入伍人员花名册"

    def _preprocess_roster_data(self, data: dict) -> dict:
        """预处理花名册数据"""
        processed = data.copy()

        # 清理空字符串
        for key, value in processed.items():
            if isinstance(value, str) and value.strip() == "":
                processed[key] = None

        # 设置默认值
        if "created_at" not in processed:
            processed["created_at"] = datetime.utcnow()
        processed["updated_at"] = datetime.utcnow()

        # 自动设置填报时间
        if not processed.get("fill_date"):
            processed["fill_date"] = date.today()

        # 自动设置登记年度
        if not processed.get("register_year"):
            processed["register_year"] = date.today().year

        return processed

    def validate_roster_data(self, data: dict, exclude_id: int = None) -> List[str]:
        """验证花名册数据"""
        errors = []

        # 必填字段验证
        if not data.get("name") or not data["name"].strip():
            errors.append("姓名不能为空")

        if not data.get("id_number") or not data["id_number"].strip():
            errors.append("身份证号不能为空")
        elif len(data["id_number"]) not in (15, 18):
            errors.append("身份证号必须是15位或18位")
        elif self.check_duplicate_id_number(data["id_number"], exclude_id):
            errors.append("身份证号已存在")

        if not data.get("county") or not data["county"].strip():
            errors.append("县（区）不能为空")

        if not data.get("town") or not data["town"].strip():
            errors.append("镇（街道）不能为空")

        if not data.get("village") or not data["village"].strip():
            errors.append("村（社区）不能为空")

        # 电话号码格式验证
        phone_fields = ["home_phone", "contact_phone", "emergency_phone"]
        for field in phone_fields:
            if data.get(field):
                phone = data[field].strip()
                cleaned = (
                    phone.replace("-", "")
                    .replace(" ", "")
                    .replace("(", "")
                    .replace(")", "")
                )
                if not cleaned.isdigit():
                    field_names = {
                        "home_phone": "家庭电话",
                        "contact_phone": "联系电话",
                        "emergency_phone": "紧急联系电话",
                    }
                    errors.append(f"{field_names[field]}格式不正确")

        # 邮箱格式验证
        if data.get("email"):
            email = data["email"].strip()
            if "@" not in email or "." not in email.split("@")[-1]:
                errors.append("电子邮箱格式不正确")

        return errors


# 创建全局实例
enlistment_roster_service = EnlistmentRosterService()
