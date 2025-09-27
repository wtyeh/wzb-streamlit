"""
武装要事记录本业务逻辑层
"""

import json
import os
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from ..models.armed_forces_record import ArmedForcesRecord
from ..repositories.armed_forces_record_repository import armed_forces_record_repository


class ArmedForcesRecordService:
    """武装要事记录本业务逻辑类"""

    def __init__(self):
        self.repository = armed_forces_record_repository
        # 设置文件上传目录 - 使用绝对路径
        self.upload_dir = Path.cwd() / "uploads" / "armed_forces_record"
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    def create_record(self, record_data: dict) -> ArmedForcesRecord:
        """创建武装要事记录"""
        # 验证必填字段
        required_fields = ["name", "occurrence_time", "location", "personnel"]
        for field in required_fields:
            if not record_data.get(field):
                raise ValueError(f"字段 {field} 是必填的")

        # 生成序号
        if "serial_number" not in record_data:
            record_data["serial_number"] = self.repository.get_next_serial_number()

        # 处理附件信息
        if "attachments" in record_data and isinstance(
            record_data["attachments"], (list, dict)
        ):
            record_data["attachments"] = json.dumps(
                record_data["attachments"], ensure_ascii=False
            )

        return self.repository.create(record_data)

    def get_record_by_id(self, record_id: int) -> Optional[ArmedForcesRecord]:
        """根据ID获取武装要事记录"""
        return self.repository.get_by_id(record_id)

    def get_all_records(self) -> List[ArmedForcesRecord]:
        """获取所有武装要事记录"""
        return self.repository.get_all()

    def update_record(
        self, record_id: int, record_data: dict
    ) -> Optional[ArmedForcesRecord]:
        """更新武装要事记录"""
        # 验证必填字段
        required_fields = ["name", "occurrence_time", "location", "personnel"]
        for field in required_fields:
            if field in record_data and not record_data[field]:
                raise ValueError(f"字段 {field} 是必填的")

        # 处理附件信息
        if "attachments" in record_data and isinstance(
            record_data["attachments"], (list, dict)
        ):
            record_data["attachments"] = json.dumps(
                record_data["attachments"], ensure_ascii=False
            )

        return self.repository.update(record_id, record_data)

    def delete_record(self, record_id: int) -> bool:
        """删除武装要事记录，同时删除所有相关附件文件夹（record_xxx）"""
        # 删除附件目录
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        record_dir = os.path.join(
            project_root, "uploads", "armed_forces_record", f"record_{record_id}"
        )
        if os.path.exists(record_dir):
            try:
                shutil.rmtree(record_dir)
            except Exception:
                pass
        return self.repository.delete(record_id)

    def search_records(
        self,
        name: Optional[str] = None,
        location: Optional[str] = None,
        personnel: Optional[str] = None,
        equipment_used: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
    ) -> List[ArmedForcesRecord]:
        """搜索武装要事记录"""
        return self.repository.search(
            name=name,
            location=location,
            personnel=personnel,
            equipment_used=equipment_used,
            start_date=start_date,
            end_date=end_date,
            limit=limit,
            offset=offset,
        )

    def get_statistics(self) -> dict:
        """获取统计信息"""
        return self.repository.get_statistics()

    def validate_record_data(self, record_data: dict) -> tuple[bool, str]:
        """验证武装要事记录数据"""
        # 检查必填字段
        required_fields = {
            "name": "名称",
            "occurrence_time": "发生时间",
            "location": "地点",
            "personnel": "人员",
        }

        for field, field_name in required_fields.items():
            if not record_data.get(field):
                return False, f"{field_name}不能为空"

        # 验证发生时间格式
        occurrence_time = record_data.get("occurrence_time")
        if occurrence_time:
            if isinstance(occurrence_time, str):
                try:
                    datetime.fromisoformat(occurrence_time.replace("Z", "+00:00"))
                except ValueError:
                    return False, "发生时间格式不正确"
            elif not isinstance(occurrence_time, datetime):
                return False, "发生时间必须是有效的日期时间"

        # 验证名称长度
        name = record_data.get("name", "")
        if len(name) > 200:
            return False, "名称不能超过200个字符"

        # 验证地点长度
        location = record_data.get("location", "")
        if len(location) > 200:
            return False, "地点不能超过200个字符"

        # 验证人员长度
        personnel = record_data.get("personnel", "")
        if len(personnel) > 500:
            return False, "人员信息不能超过500个字符"

        # 验证动用装备长度
        equipment_used = record_data.get("equipment_used", "")
        if equipment_used and len(equipment_used) > 500:
            return False, "动用装备信息不能超过500个字符"

        return True, "验证通过"

    def get_locations_for_dropdown(self) -> List[str]:
        """获取地点列表用于下拉选择"""
        records = self.get_all_records()
        locations = set()
        for record in records:
            if record.location:
                locations.add(record.location)
        return sorted(list(locations))

    def get_personnel_for_dropdown(self) -> List[str]:
        """获取人员列表用于下拉选择"""
        records = self.get_all_records()
        personnel_set = set()
        for record in records:
            if record.personnel:
                # 分割多个人员名称
                personnel_list = [
                    p.strip() for p in record.personnel.split(",") if p.strip()
                ]
                personnel_set.update(personnel_list)
        return sorted(list(personnel_set))

    def get_equipment_for_dropdown(self) -> List[str]:
        """获取装备列表用于下拉选择"""
        records = self.get_all_records()
        equipment_set = set()
        for record in records:
            if record.equipment_used:
                # 分割多个装备名称
                equipment_list = [
                    e.strip() for e in record.equipment_used.split(",") if e.strip()
                ]
                equipment_set.update(equipment_list)
        return sorted(list(equipment_set))

    def save_attachment_file(self, record_id: int, uploaded_file, filename: str) -> str:
        """保存附件文件到磁盘并返回 uploads/armed_forces_record/record_xxx/xxx.ext 形式的相对路径，文件操作用绝对路径"""
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        record_dir = os.path.join(
            project_root, "uploads", "armed_forces_record", f"record_{record_id}"
        )
        os.makedirs(record_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_extension = Path(filename).suffix
        base_name = Path(filename).stem
        unique_filename = f"{base_name}_{timestamp}{file_extension}"
        abs_file_path = os.path.join(record_dir, unique_filename)
        with open(abs_file_path, "wb") as f:
            f.write(uploaded_file.getvalue())
        rel_path = os.path.relpath(abs_file_path, project_root).replace("\\", "/")
        return rel_path

    def get_attachment_file_path(self, record_id: int, filename: str) -> Optional[str]:
        """获取附件文件的相对路径（uploads/armed_forces_record/record_xxx/xxx.ext）"""
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        record_dir = os.path.join(
            "uploads", "armed_forces_record", f"record_{record_id}"
        )
        abs_record_dir = os.path.join(project_root, record_dir)
        if not os.path.exists(abs_record_dir):
            return None
        for file in os.listdir(abs_record_dir):
            if filename in file:
                rel_path = os.path.join(record_dir, file).replace("\\", "/")
                return rel_path
        return None

    def delete_attachment_file(self, file_path: str) -> bool:
        """删除附件文件，file_path 必须为 uploads/armed_forces_record/record_xxx/xxx.ext 形式的相对路径"""
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        abs_file_path = os.path.join(project_root, file_path)
        try:
            if os.path.exists(abs_file_path):
                os.remove(abs_file_path)
                return True
            return False
        except Exception:
            return False

    def parse_attachments(self, record: ArmedForcesRecord) -> List[Dict[str, Any]]:
        """解析附件信息"""
        if not record.attachments:
            return []

        try:
            attachments_data = json.loads(record.attachments)
            if isinstance(attachments_data, list):
                return attachments_data
            elif isinstance(attachments_data, dict):
                return [attachments_data]
            else:
                return []
        except (json.JSONDecodeError, TypeError):
            return []


# 创建全局实例
armed_forces_record_service = ArmedForcesRecordService()
