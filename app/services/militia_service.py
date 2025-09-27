"""
基干民兵服务层 - 业务逻辑处理
"""

import os
from datetime import date, datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from sqlalchemy import func

from ..database import get_db_context
from ..models.militia import Militia
from ..repositories.militia_repository import (
    MilitiaRepositoryInterface,
    militia_repository,
)
from ..validators.militia_validator import (
    FIELD_NAME_MAPPING,
    validate_militia_data_with_pydantic,
)


class MilitiaService:
    def get_available_education_levels(self) -> List[str]:
        """获取所有已有的文化程度（去重）"""
        return self.repository.get_all_education_levels()

    """基干民兵服务类"""

    def __init__(self, repository: MilitiaRepositoryInterface = None):
        self.repository = repository or militia_repository

    def get_all_militias(self) -> List[Militia]:
        """获取所有基干民兵"""
        return self.repository.get_all()

    def get_militia_by_id(self, militia_id: int) -> Optional[Militia]:
        """根据ID获取基干民兵"""
        if militia_id <= 0:
            raise ValueError("基干民兵ID必须大于0")
        return self.repository.get_by_id(militia_id)

    def get_available_political_statuses(self) -> List[str]:
        """获取所有已有的政治面貌（去重）"""
        return self.repository.get_all_political_statuses()

    def get_available_positions(self) -> List[str]:
        """获取所有已有的部职别（去重）"""
        return self.repository.get_all_positions()

    def create_militia(self, militia_data: Dict[str, Any]) -> Militia:
        """创建基干民兵，photo 字段始终为相对路径"""
        if not militia_data.get("name") or not militia_data["name"].strip():
            raise ValueError("姓名是必填字段")

        # 只保留 photo 字段的相对路径
        photo = militia_data.get("photo")
        if photo:
            # 只保留 uploads/ 开头的部分
            idx = photo.find("uploads/")
            if idx >= 0:
                photo = photo[idx:].replace("\\", "/")
            else:
                photo = None

        militia = Militia(
            name=militia_data["name"].strip(),
            photo=photo,
            birth_date=militia_data.get("birth_date"),
            id_number=militia_data.get("id_number"),
            gender=militia_data.get("gender"),
            political_status=militia_data.get("political_status"),
            education_level=militia_data.get("education_level"),
            is_veteran=militia_data.get("is_veteran", False),
            has_military_training=militia_data.get("has_military_training", False),
            is_professional_match=militia_data.get("is_professional_match", False),
            position=militia_data.get("position"),
            unit=militia_data.get("unit"),
            contact=militia_data.get("contact"),
            address=militia_data.get("address"),
            enlist_date=militia_data.get("enlist_date"),
            service_years=militia_data.get("service_years"),
            specialty=militia_data.get("specialty"),
            training_record=militia_data.get("training_record"),
        )
        return self.repository.create(militia)

    def update_militia(self, militia_id: int, militia_data: Dict[str, Any]) -> Militia:
        """更新基干民兵，photo 字段始终为相对路径"""
        existing_militia = self.repository.get_by_id(militia_id)
        if not existing_militia:
            raise ValueError(f"基干民兵 ID {militia_id} 不存在")

        if not militia_data.get("name") or not militia_data["name"].strip():
            raise ValueError("姓名是必填字段")

        # 只保留 photo 字段的相对路径
        photo = militia_data.get("photo")
        if photo:
            idx = photo.find("uploads/")
            if idx >= 0:
                photo = photo[idx:].replace("\\", "/")
            else:
                photo = None

        existing_militia.name = militia_data["name"].strip()
        existing_militia.photo = photo
        existing_militia.birth_date = militia_data.get("birth_date")
        existing_militia.id_number = militia_data.get("id_number")
        existing_militia.gender = militia_data.get("gender")
        existing_militia.political_status = militia_data.get("political_status")
        existing_militia.education_level = militia_data.get("education_level")
        existing_militia.is_veteran = militia_data.get("is_veteran", False)
        existing_militia.has_military_training = militia_data.get(
            "has_military_training", False
        )
        existing_militia.is_professional_match = militia_data.get(
            "is_professional_match", False
        )
        existing_militia.position = militia_data.get("position")
        existing_militia.unit = militia_data.get("unit")
        existing_militia.contact = militia_data.get("contact")
        existing_militia.address = militia_data.get("address")
        existing_militia.enlist_date = militia_data.get("enlist_date")
        existing_militia.service_years = militia_data.get("service_years")
        existing_militia.specialty = militia_data.get("specialty")
        existing_militia.training_record = militia_data.get("training_record")
        return self.repository.update(existing_militia)

    def delete_militia(self, militia_id: int) -> bool:
        """删除基干民兵"""
        if militia_id <= 0:
            raise ValueError("基干民兵ID必须大于0")

        # 检查基干民兵是否存在
        militia = self.repository.get_by_id(militia_id)
        if not militia:
            raise ValueError(f"基干民兵 ID {militia_id} 不存在")

        # 删除照片文件（拼接绝对路径）
        if militia.photo:
            abs_photo_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                militia.photo,
            )
            if os.path.exists(abs_photo_path):
                try:
                    os.remove(abs_photo_path)
                except OSError:
                    pass  # 忽略文件删除错误

        return self.repository.delete(militia_id)

    def delete_militias_batch(self, militia_ids: List[int]) -> int:
        """批量删除基干民兵"""
        if not militia_ids:
            raise ValueError("请选择要删除的基干民兵")

        # 获取所有要删除的基干民兵信息，用于删除照片
        militias_to_delete = []
        for militia_id in militia_ids:
            militia = self.repository.get_by_id(militia_id)
            if militia:
                militias_to_delete.append(militia)

        # 删除照片文件（拼接绝对路径）
        for militia in militias_to_delete:
            if militia.photo:
                abs_photo_path = os.path.join(
                    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                    militia.photo,
                )
                if os.path.exists(abs_photo_path):
                    try:
                        os.remove(abs_photo_path)
                    except OSError:
                        pass  # 忽略文件删除错误

        return self.repository.delete_batch(militia_ids)

    def get_militias_by_position(self, position: str) -> List[Militia]:
        """根据部职别获取基干民兵"""
        if not position:
            raise ValueError("部职别不能为空")
        return self.repository.get_by_position(position)

    def get_militias_by_unit(self, unit: str) -> List[Militia]:
        """根据单位获取基干民兵"""
        if not unit:
            raise ValueError("单位不能为空")
        return self.repository.get_by_unit(unit)

    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        # 直接从repository获取基础数据
        try:
            with get_db_context() as session:
                # 基本统计
                total_count = session.query(Militia).count()

                # 部职别统计
                position_stats = {}
                position_query = (
                    session.query(Militia.position, func.count(Militia.id))
                    .group_by(Militia.position)
                    .all()
                )
                for position, count in position_query:
                    pos = position or "未设置"
                    position_stats[pos] = count

                # 单位统计
                unit_stats = {}
                unit_query = (
                    session.query(Militia.unit, func.count(Militia.id))
                    .group_by(Militia.unit)
                    .all()
                )
                for unit, count in unit_query:
                    unit_name = unit or "未设置"
                    unit_stats[unit_name] = count

                # 年龄统计
                age_stats = {}
                today = date.today()
                militias_with_birth = (
                    session.query(Militia).filter(Militia.birth_date.isnot(None)).all()
                )
                for militia in militias_with_birth:
                    birth_date = militia.birth_date
                    age = today.year - birth_date.year
                    if today.month < birth_date.month or (
                        today.month == birth_date.month and today.day < birth_date.day
                    ):
                        age -= 1
                    age_stats[age] = age_stats.get(age, 0) + 1

                # 照片统计
                has_photo_count = (
                    session.query(Militia)
                    .filter(Militia.photo.isnot(None), Militia.photo != "")
                    .count()
                )
                no_photo_count = total_count - has_photo_count

                return {
                    "total_militias": total_count,
                    "position_stats": position_stats,
                    "unit_stats": unit_stats,
                    "age_stats": age_stats,
                    "has_photo_count": has_photo_count,
                    "no_photo_count": no_photo_count,
                }
        except Exception as e:
            raise RuntimeError(f"获取统计信息失败: {str(e)}")

    def save_uploaded_photo(
        self, uploaded_file, militia_id: Optional[int] = None
    ) -> str:
        """保存上传的照片文件，返回 uploads/militias/xxx.jpg 形式的相对路径"""
        if not uploaded_file:
            raise ValueError("未提供文件")

        # 创建上传目录
        upload_dir = Path(__file__).parent.parent.parent / "uploads" / "militias"
        upload_dir.mkdir(parents=True, exist_ok=True)

        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_extension = (
            uploaded_file.name.split(".")[-1] if "." in uploaded_file.name else "jpg"
        )

        if militia_id:
            filename = f"militia_{militia_id}_{timestamp}.{file_extension}"
        else:
            filename = f"militia_new_{timestamp}.{file_extension}"

        file_path = upload_dir / filename

        # 保存文件
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        # 返回 uploads/militias/xxx.jpg 形式的相对路径
        rel_path = f"uploads/militias/{filename}"
        return rel_path

    def validate_militia_data(self, militia_data: Dict[str, Any]) -> Dict[str, str]:
        """验证基干民兵数据 - 使用 Pydantic

        Returns:
            Dict[str, str]: 字段名与错误信息的映射
        """
        # 使用 Pydantic 验证器
        validated_data, errors = validate_militia_data_with_pydantic(militia_data)

        # 将字段名转换为中文
        chinese_errors = {}
        for field_name, error_message in errors.items():
            chinese_field_name = FIELD_NAME_MAPPING.get(field_name, field_name)
            chinese_errors[field_name] = error_message

        return chinese_errors


# 默认服务实例
militia_service = MilitiaService()
