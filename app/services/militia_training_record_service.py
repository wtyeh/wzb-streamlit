"""
民兵军事训练统计表服务层
"""

from datetime import datetime
from typing import Any, Dict, List, Optional

from ..models.militia_training_record import MilitiaTrainingRecord
from ..repositories.militia_training_record_repository import (
    MilitiaTrainingRecordRepository,
)


class MilitiaTrainingRecordService:
    """民兵军事训练统计表服务类"""

    def __init__(self):
        self.repository = MilitiaTrainingRecordRepository()

    def create_record(self, record_data: Dict[str, Any]) -> MilitiaTrainingRecord:
        """创建记录"""
        return self.repository.create(record_data)

    def get_record_by_id(self, record_id: int) -> Optional[MilitiaTrainingRecord]:
        """根据ID获取记录"""
        return self.repository.get_by_id(record_id)

    def get_all_records(self) -> List[MilitiaTrainingRecord]:
        """获取所有记录"""
        return self.repository.get_all()

    def update_record(self, record_id: int, record_data: Dict[str, Any]) -> bool:
        """更新记录"""
        return self.repository.update(record_id, record_data)

    def delete_record(self, record_id: int) -> bool:
        """删除记录"""
        return self.repository.delete(record_id)

    def delete_multiple_records(self, record_ids: List[int]) -> int:
        """批量删除记录"""
        return self.repository.delete_multiple(record_ids)

    def search_records(self, criteria: Dict[str, Any]) -> List[MilitiaTrainingRecord]:
        """搜索记录"""
        return self.repository.search(criteria)

    def validate_record_data(self, record_data: Dict[str, Any]) -> tuple[bool, str]:
        """验证记录数据（除备注外均为必填）"""
        # 必填项
        required_fields = {
            "training_date": "日期",
            "training_time": "时间",
            "training_unit": "参训分队",
            "authorized_strength": "编制人数",
            "participants_count": "参训人数",
            "training_content": "训练内容",
            "training_location": "训练地点",
            "organizer": "组训者",
        }

        for field, name in required_fields.items():
            value = record_data.get(field)
            if value is None or (isinstance(value, str) and not value.strip()):
                return False, f"{name}不能为空"

        # 长度限制
        if len(str(record_data.get("training_unit", ""))) > 200:
            return False, "参训分队长度不能超过200个字符"
        if len(str(record_data.get("training_content", ""))) > 500:
            return False, "训练内容长度不能超过500个字符"
        if len(str(record_data.get("training_location", ""))) > 200:
            return False, "训练地点长度不能超过200个字符"
        if len(str(record_data.get("organizer", ""))) > 100:
            return False, "组训者长度不能超过100个字符"

        # 数值校验
        try:
            auth = int(record_data.get("authorized_strength"))
            participants = int(record_data.get("participants_count"))
        except (TypeError, ValueError):
            return False, "编制人数与参训人数必须为数字"

        if auth < 0 or participants < 0:
            return False, "编制人数与参训人数不能为负数"
        if participants > auth:
            return False, "参训人数不能大于编制人数"

        # 参训率一致性（若提供）
        pr = record_data.get("participation_rate")
        if pr is not None:
            try:
                pr_val = float(pr)
                # 参与率以小数表示（0-1），此处做合理范围校验
                if pr_val < 0 or pr_val > 1:
                    return False, "参训率必须在0和1之间"
            except (TypeError, ValueError):
                return False, "参训率格式不正确"

        return True, ""


militia_training_record_service = MilitiaTrainingRecordService()
