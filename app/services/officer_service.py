"""
专武干部服务层 - 业务逻辑处理
"""

import os
from datetime import date, datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from sqlalchemy import func

from ..database import get_db_context
from ..models.officer import Officer
from ..repositories.officer_repository import (
    OfficerRepositoryInterface,
    officer_repository,
)
from ..validators.officer_validator import validate_officer_data_with_pydantic


class OfficerService:
    """专武干部业务服务"""

    def __init__(self, repository: OfficerRepositoryInterface = None):
        self.repository = repository or officer_repository

    def get_available_positions(self) -> List[str]:
        """获取所有可用的职务（去重且非空）"""
        return self.repository.get_available_positions()

    def get_all_officers(self) -> List[Officer]:
        """获取所有专武干部"""
        return self.repository.get_all()

    def get_officer_by_id(self, officer_id: int) -> Optional[Officer]:
        """根据ID获取专武干部"""
        if officer_id <= 0:
            raise ValueError("专武干部ID必须大于0")
        return self.repository.get_by_id(officer_id)

    def create_officer(self, officer_data: Dict[str, Any]) -> Officer:
        """创建专武干部"""
        # 使用 Pydantic 验证数据
        validated_data, errors = validate_officer_data_with_pydantic(officer_data)

        if errors:
            # 将错误字典转换为错误消息列表
            error_messages = list(errors.values())
            raise ValueError("; ".join(error_messages))

        # 创建Officer对象
        officer = Officer(
            name=validated_data.name,
            photo=validated_data.photo,
            birth_date=validated_data.birth_date,
            position=validated_data.position,
            contact=validated_data.contact,
            start_date=validated_data.start_date,
            service_experience=validated_data.service_experience,
            training=validated_data.training,
            qualification=validated_data.qualification,
        )

        return self.repository.create(officer)

    def update_officer(self, officer_id: int, officer_data: Dict[str, Any]) -> Officer:
        """更新专武干部"""
        # 验证专武干部是否存在
        existing_officer = self.repository.get_by_id(officer_id)
        if not existing_officer:
            raise ValueError(f"专武干部 ID {officer_id} 不存在")

        # 使用 Pydantic 验证数据
        validated_data, errors = validate_officer_data_with_pydantic(officer_data)

        if errors:
            # 将错误字典转换为错误消息列表
            error_messages = list(errors.values())
            raise ValueError("; ".join(error_messages))

        # 更新字段
        existing_officer.name = validated_data.name
        existing_officer.photo = validated_data.photo
        existing_officer.birth_date = validated_data.birth_date
        existing_officer.position = validated_data.position
        existing_officer.contact = validated_data.contact
        existing_officer.start_date = validated_data.start_date
        existing_officer.service_experience = validated_data.service_experience
        existing_officer.training = validated_data.training
        existing_officer.qualification = validated_data.qualification

        return self.repository.update(existing_officer)

    def delete_officer(self, officer_id: int) -> bool:
        """删除专武干部"""
        if officer_id <= 0:
            raise ValueError("专武干部ID必须大于0")

        # 检查专武干部是否存在
        existing_officer = self.repository.get_by_id(officer_id)
        if not existing_officer:
            raise ValueError(f"专武干部 ID {officer_id} 不存在")

        # 删除关联的照片文件（拼接绝对路径）
        if existing_officer.photo:
            abs_photo_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                existing_officer.photo,
            )
            if os.path.exists(abs_photo_path):
                try:
                    os.remove(abs_photo_path)
                except OSError:
                    pass  # 忽略文件删除错误

        return self.repository.delete(officer_id)

    def delete_officers_batch(self, officer_ids: List[int]) -> int:
        """批量删除专武干部"""
        if not officer_ids:
            return 0

        # 验证ID列表
        invalid_ids = [oid for oid in officer_ids if oid <= 0]
        if invalid_ids:
            raise ValueError(f"无效的专武干部ID: {invalid_ids}")

        # 获取要删除的专武干部信息（用于删除照片）
        officers_to_delete = []
        for officer_id in officer_ids:
            officer = self.repository.get_by_id(officer_id)
            if officer:
                officers_to_delete.append(officer)

        # 删除关联的照片文件（拼接绝对路径）
        for officer in officers_to_delete:
            if officer.photo:
                abs_photo_path = os.path.join(
                    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                    officer.photo,
                )
                if os.path.exists(abs_photo_path):
                    try:
                        os.remove(abs_photo_path)
                    except OSError:
                        pass  # 忽略文件删除错误

        return self.repository.delete_batch(officer_ids)

    def get_officers_by_position(self, position: str) -> List[Officer]:
        """根据职务获取专武干部"""
        if not position:
            raise ValueError("职务不能为空")
        return self.repository.get_by_position(position)

    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        # 直接从repository获取基础数据
        try:
            with get_db_context() as session:
                # 基本统计
                total_count = session.query(Officer).count()

                # 职务统计
                position_stats = {}
                position_query = (
                    session.query(Officer.position, func.count(Officer.id))
                    .group_by(Officer.position)
                    .all()
                )
                for position, count in position_query:
                    pos = position or "未设置"
                    position_stats[pos] = count

                # 年龄统计
                age_stats = {}
                today = date.today()
                officers_with_birth = (
                    session.query(Officer).filter(Officer.birth_date.isnot(None)).all()
                )
                for officer in officers_with_birth:
                    birth_date = officer.birth_date
                    age = today.year - birth_date.year
                    if today.month < birth_date.month or (
                        today.month == birth_date.month and today.day < birth_date.day
                    ):
                        age -= 1
                    age_stats[age] = age_stats.get(age, 0) + 1

                # 照片统计
                has_photo_count = (
                    session.query(Officer)
                    .filter(Officer.photo.isnot(None), Officer.photo != "")
                    .count()
                )
                no_photo_count = total_count - has_photo_count

                return {
                    "total_officers": total_count,
                    "position_stats": position_stats,
                    "age_stats": age_stats,
                    "has_photo_count": has_photo_count,
                    "no_photo_count": no_photo_count,
                }
        except Exception as e:
            raise RuntimeError(f"获取统计信息失败: {str(e)}")

    def save_uploaded_photo(
        self, uploaded_file, officer_id: Optional[int] = None
    ) -> str:
        """保存上传的照片文件"""
        if not uploaded_file:
            raise ValueError("未提供文件")

        # 创建上传目录
        upload_dir = Path(__file__).parent.parent.parent / "uploads" / "officers"
        upload_dir.mkdir(parents=True, exist_ok=True)

        # 生成文件名
        file_extension = uploaded_file.name.split(".")[-1].lower()
        if file_extension not in ["jpg", "jpeg", "png"]:
            raise ValueError("只支持 JPG、JPEG、PNG 格式的图片")

        if officer_id:
            filename = f"officer_{officer_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{file_extension}"
        else:
            filename = f"officer_new_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{file_extension}"

        file_path = upload_dir / filename

        # 保存文件
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        # 返回相对路径（相对于项目根目录）
        rel_path = os.path.relpath(file_path, Path(__file__).parent.parent.parent)
        return rel_path.replace("\\", "/")

    def validate_officer_data(self, officer_data: Dict[str, Any]) -> List[str]:
        """验证专武干部数据 - 使用Pydantic验证器"""
        # 使用 Pydantic 验证数据
        validated_data, errors = validate_officer_data_with_pydantic(officer_data)

        if errors:
            # 将错误字典转换为错误消息列表
            return list(errors.values())

        return []  # 没有错误


# 默认服务实例
officer_service = OfficerService()
