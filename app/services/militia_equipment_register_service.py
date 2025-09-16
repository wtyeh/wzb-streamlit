"""
民兵装备器材出入库登记本服务层
"""

import os
from datetime import date, datetime
from typing import Any, Dict, List, Optional

from ..models.militia_equipment_register import MilitiaEquipmentRegister
from ..repositories.militia_equipment_register_repository import (
    militia_equipment_register_repository,
)


class MilitiaEquipmentRegisterService:
    """民兵装备器材出入库登记本服务类"""

    def __init__(self):
        self.repository = militia_equipment_register_repository

    def create_register(
        self, register_data: Dict[str, Any]
    ) -> MilitiaEquipmentRegister:
        """创建登记记录"""
        # 处理日期时间字段
        if isinstance(register_data.get("outbound_time"), str):
            try:
                register_data["outbound_time"] = datetime.strptime(
                    register_data["outbound_time"], "%Y-%m-%d %H:%M"
                )
            except ValueError:
                try:
                    register_data["outbound_time"] = datetime.strptime(
                        register_data["outbound_time"], "%Y-%m-%d"
                    )
                except ValueError:
                    register_data["outbound_time"] = None

        if isinstance(register_data.get("inbound_time"), str):
            try:
                register_data["inbound_time"] = datetime.strptime(
                    register_data["inbound_time"], "%Y-%m-%d %H:%M"
                )
            except ValueError:
                try:
                    register_data["inbound_time"] = datetime.strptime(
                        register_data["inbound_time"], "%Y-%m-%d"
                    )
                except ValueError:
                    register_data["inbound_time"] = None

        return self.repository.create(register_data)

    def get_register_by_id(
        self, register_id: int
    ) -> Optional[MilitiaEquipmentRegister]:
        """根据ID获取登记记录"""
        return self.repository.get_by_id(register_id)

    def get_all_registers(self) -> List[MilitiaEquipmentRegister]:
        """获取所有登记记录"""
        return self.repository.get_all()

    def update_register(self, register_id: int, register_data: Dict[str, Any]) -> bool:
        """更新登记记录"""
        # 处理日期时间字段
        if isinstance(register_data.get("outbound_time"), str):
            try:
                register_data["outbound_time"] = datetime.strptime(
                    register_data["outbound_time"], "%Y-%m-%d %H:%M"
                )
            except ValueError:
                try:
                    register_data["outbound_time"] = datetime.strptime(
                        register_data["outbound_time"], "%Y-%m-%d"
                    )
                except ValueError:
                    register_data["outbound_time"] = None

        if isinstance(register_data.get("inbound_time"), str):
            try:
                register_data["inbound_time"] = datetime.strptime(
                    register_data["inbound_time"], "%Y-%m-%d %H:%M"
                )
            except ValueError:
                try:
                    register_data["inbound_time"] = datetime.strptime(
                        register_data["inbound_time"], "%Y-%m-%d"
                    )
                except ValueError:
                    register_data["inbound_time"] = None

        return self.repository.update(register_id, register_data)

    def delete_register(self, register_id: int) -> bool:
        """删除登记记录"""
        return self.repository.delete(register_id)

    def delete_multiple_registers(self, register_ids: List[int]) -> int:
        """批量删除登记记录"""
        return self.repository.delete_multiple(register_ids)

    def search_registers(
        self, filters: Dict[str, Any]
    ) -> List[MilitiaEquipmentRegister]:
        """根据条件搜索登记记录"""
        # 清理空字符串参数
        clean_filters = {}
        for key, value in filters.items():
            if isinstance(value, str) and value.strip():
                clean_filters[key] = value.strip()
            elif value is not None and not isinstance(value, str):
                clean_filters[key] = value

        return self.repository.search(clean_filters)

    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        return self.repository.get_statistics()

    def validate_register_data(self, register_data: Dict[str, Any]) -> List[str]:
        """验证登记数据"""
        errors = []

        # 必填字段验证
        if not register_data.get("name"):
            errors.append("器材名称不能为空")

        # 数量验证
        quantity = register_data.get("quantity")
        if quantity is not None:
            try:
                quantity = int(quantity)
                if quantity < 0:
                    errors.append("数量不能为负数")
            except (ValueError, TypeError):
                errors.append("数量必须是有效的数字")

        # 时间逻辑验证
        outbound_time = register_data.get("outbound_time")
        inbound_time = register_data.get("inbound_time")

        if outbound_time and inbound_time:
            if isinstance(outbound_time, str):
                try:
                    outbound_time = datetime.strptime(outbound_time, "%Y-%m-%d %H:%M")
                except ValueError:
                    try:
                        outbound_time = datetime.strptime(outbound_time, "%Y-%m-%d")
                    except ValueError:
                        outbound_time = None

            if isinstance(inbound_time, str):
                try:
                    inbound_time = datetime.strptime(inbound_time, "%Y-%m-%d %H:%M")
                except ValueError:
                    try:
                        inbound_time = datetime.strptime(inbound_time, "%Y-%m-%d")
                    except ValueError:
                        inbound_time = None

            if outbound_time and inbound_time and outbound_time > inbound_time:
                errors.append("出库时间不能晚于入库时间")

        return errors

    def export_to_excel(self, registers: List[MilitiaEquipmentRegister]) -> bytes:
        """导出为Excel文件"""
        try:
            import io

            import pandas as pd

            # 准备数据
            data = []
            for register in registers:
                row = {
                    "序号": register.serial_number,
                    "器材名称": register.name,
                    "出库时间": (
                        register.outbound_time.strftime("%Y-%m-%d %H:%M")
                        if register.outbound_time
                        else ""
                    ),
                    "入库时间": (
                        register.inbound_time.strftime("%Y-%m-%d %H:%M")
                        if register.inbound_time
                        else ""
                    ),
                    "数量": register.quantity,
                    "经办人": register.handler,
                    "批准人": register.approver,
                    "备注": register.remarks,
                }
                data.append(row)

            df = pd.DataFrame(data)

            # 创建Excel文件
            buffer = io.BytesIO()
            with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
                df.to_excel(writer, sheet_name="民兵装备器材出入库登记本", index=False)

            return buffer.getvalue()
        except ImportError:
            raise Exception("需要安装pandas和openpyxl库才能导出Excel文件")

    def import_from_excel(self, file_content: bytes) -> Dict[str, Any]:
        """从Excel文件导入数据"""
        try:
            import io

            import pandas as pd

            # 读取Excel文件
            buffer = io.BytesIO(file_content)
            df = pd.read_excel(buffer, sheet_name=0)

            success_count = 0
            error_count = 0
            errors = []

            for index, row in df.iterrows():
                try:
                    register_data = {
                        "serial_number": row.get("序号"),
                        "name": row.get("器材名称"),
                        "outbound_time": row.get("出库时间"),
                        "inbound_time": row.get("入库时间"),
                        "quantity": row.get("数量"),
                        "handler": row.get("经办人"),
                        "approver": row.get("批准人"),
                        "remarks": row.get("备注"),
                    }

                    # 验证数据
                    validation_errors = self.validate_register_data(register_data)
                    if validation_errors:
                        errors.append(f"第{index+2}行: {', '.join(validation_errors)}")
                        error_count += 1
                        continue

                    # 创建记录
                    self.create_register(register_data)
                    success_count += 1

                except Exception as e:
                    errors.append(f"第{index+2}行: {str(e)}")
                    error_count += 1

            return {
                "success_count": success_count,
                "error_count": error_count,
                "errors": errors,
            }

        except ImportError:
            raise Exception("需要安装pandas和openpyxl库才能导入Excel文件")
        except Exception as e:
            raise Exception(f"导入文件时发生错误: {str(e)}")


# 创建全局实例
militia_equipment_register_service = MilitiaEquipmentRegisterService()
# 创建全局实例
militia_equipment_register_service = MilitiaEquipmentRegisterService()
