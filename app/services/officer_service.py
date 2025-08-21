"""
专武干部服务层 - 业务逻辑处理
"""
import os
from datetime import date, datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from ..models.officer import Officer
from ..repositories.officer_repository import (
    OfficerRepositoryInterface,
    officer_repository,
)


class OfficerService:
    """专武干部业务服务"""
    
    def __init__(self, repository: OfficerRepositoryInterface = None):
        self.repository = repository or officer_repository
    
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
        # 验证必填字段
        if not officer_data.get("name") or not officer_data["name"].strip():
            raise ValueError("姓名是必填字段")
        
        # 创建Officer对象
        officer = Officer(
            name=officer_data["name"].strip(),
            photo=officer_data.get("photo"),
            birth_date=officer_data.get("birth_date"),
            position=officer_data.get("position"),
            contact=officer_data.get("contact"),
            start_date=officer_data.get("start_date"),
            service_experience=officer_data.get("service_experience"),
            training=officer_data.get("training"),
            qualification=officer_data.get("qualification")
        )
        
        return self.repository.create(officer)
    
    def update_officer(self, officer_id: int, officer_data: Dict[str, Any]) -> Officer:
        """更新专武干部"""
        # 验证专武干部是否存在
        existing_officer = self.repository.get_by_id(officer_id)
        if not existing_officer:
            raise ValueError(f"专武干部 ID {officer_id} 不存在")
        
        # 验证必填字段
        if not officer_data.get("name") or not officer_data["name"].strip():
            raise ValueError("姓名是必填字段")
        
        # 更新字段
        existing_officer.name = officer_data["name"].strip()
        existing_officer.photo = officer_data.get("photo")
        existing_officer.birth_date = officer_data.get("birth_date")
        existing_officer.position = officer_data.get("position")
        existing_officer.contact = officer_data.get("contact")
        existing_officer.start_date = officer_data.get("start_date")
        existing_officer.service_experience = officer_data.get("service_experience")
        existing_officer.training = officer_data.get("training")
        existing_officer.qualification = officer_data.get("qualification")
        
        return self.repository.update(existing_officer)
    
    def delete_officer(self, officer_id: int) -> bool:
        """删除专武干部"""
        if officer_id <= 0:
            raise ValueError("专武干部ID必须大于0")
        
        # 检查专武干部是否存在
        existing_officer = self.repository.get_by_id(officer_id)
        if not existing_officer:
            raise ValueError(f"专武干部 ID {officer_id} 不存在")
        
        # 删除关联的照片文件
        if existing_officer.photo and os.path.exists(existing_officer.photo):
            try:
                os.remove(existing_officer.photo)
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
        
        # 删除关联的照片文件
        for officer in officers_to_delete:
            if officer.photo and os.path.exists(officer.photo):
                try:
                    os.remove(officer.photo)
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
            from sqlalchemy import func

            from ..database_new import get_db_context
            
            with get_db_context() as session:
                # 基本统计
                total_count = session.query(Officer).count()
                
                # 职务统计
                position_stats = {}
                position_query = session.query(Officer.position, func.count(Officer.id)).group_by(Officer.position).all()
                for position, count in position_query:
                    pos = position or "未设置"
                    position_stats[pos] = count
                
                # 年龄统计
                age_stats = {}
                today = date.today()
                officers_with_birth = session.query(Officer).filter(Officer.birth_date.isnot(None)).all()
                for officer in officers_with_birth:
                    birth_date = officer.birth_date
                    age = today.year - birth_date.year
                    if today.month < birth_date.month or (today.month == birth_date.month and today.day < birth_date.day):
                        age -= 1
                    age_stats[age] = age_stats.get(age, 0) + 1
                
                # 照片统计
                has_photo_count = session.query(Officer).filter(Officer.photo.isnot(None), Officer.photo != '').count()
                no_photo_count = total_count - has_photo_count
                
                return {
                    "total_officers": total_count,
                    "position_stats": position_stats,
                    "age_stats": age_stats,
                    "has_photo_count": has_photo_count,
                    "no_photo_count": no_photo_count
                }
        except Exception as e:
            raise RuntimeError(f"获取统计信息失败: {str(e)}")
    
    def save_uploaded_photo(self, uploaded_file, officer_id: Optional[int] = None) -> str:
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
        
        return str(file_path)
    
    def validate_officer_data(self, officer_data: Dict[str, Any]) -> List[str]:
        """验证专武干部数据"""
        errors = []
        
        # 验证姓名
        if not officer_data.get("name") or not officer_data["name"].strip():
            errors.append("姓名不能为空")
        
        # 验证职务
        if officer_data.get("position"):
            valid_positions = ["武装部教导员", "武装部部长", "武装部干事"]
            if officer_data["position"] not in valid_positions:
                errors.append(f"职务必须是以下之一: {', '.join(valid_positions)}")
        
        # 验证日期
        if officer_data.get("birth_date"):
            if isinstance(officer_data["birth_date"], str):
                try:
                    datetime.strptime(officer_data["birth_date"], "%Y-%m-%d")
                except ValueError:
                    errors.append("出生年月格式不正确")
        
        if officer_data.get("start_date"):
            if isinstance(officer_data["start_date"], str):
                try:
                    datetime.strptime(officer_data["start_date"], "%Y-%m-%d")
                except ValueError:
                    errors.append("任职时间格式不正确")
        
        return errors


# 默认服务实例
officer_service = OfficerService()
