"""
退伍军人花名册服务
"""

import io
import os
import re
from datetime import date, datetime
from typing import Dict, List, Optional

import streamlit as st

from ..models.veteran_roster import VeteranRoster
from ..repositories.veteran_roster_repository import veteran_roster_repository


class VeteranRosterService:
    """退伍军人花名册服务"""

    def __init__(self):
        self.repository = veteran_roster_repository

    def get_all_rosters(self) -> List[VeteranRoster]:
        """获取所有退伍军人记录"""
        return self.repository.get_all()

    def get_roster_by_id(self, roster_id: int) -> Optional[VeteranRoster]:
        """根据ID获取退伍军人记录"""
        return self.repository.get_by_id(roster_id)

    def create_roster(self, roster_data: dict) -> VeteranRoster:
        """创建新的退伍军人记录"""
        return self.repository.create(roster_data)

    def update_roster(
        self, roster_id: int, roster_data: dict
    ) -> Optional[VeteranRoster]:
        """更新退伍军人记录"""
        return self.repository.update(roster_id, roster_data)

    def delete_roster(self, roster_id: int) -> bool:
        """删除退伍军人记录，删除照片文件（用绝对路径），photo 字段只用相对路径"""
        roster = self.get_roster_by_id(roster_id)
        if roster and getattr(roster, "photo", None):
            project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            abs_photo_path = os.path.join(project_root, roster.photo)
            try:
                if os.path.exists(abs_photo_path):
                    os.remove(abs_photo_path)
            except Exception:
                pass
        return self.repository.delete(roster_id)

    def delete_rosters(self, roster_ids: List[int]) -> int:
        """批量删除退伍军人记录，同时删除对应照片文件（用绝对路径）"""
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
        return self.repository.delete_multiple(roster_ids)

    def get_counties(self) -> List[str]:
        """获取所有县（区）"""
        return sorted(self.repository.get_counties())

    def get_towns(self, county: str = None) -> List[str]:
        """获取所有镇（街道）"""
        return sorted(self.repository.get_towns(county))

    def get_villages(self, county: str = None, town: str = None) -> List[str]:
        """获取所有村（社区）"""
        return sorted(self.repository.get_villages(county, town))

    def get_military_branches(self) -> List[str]:
        """获取所有军兵种"""
        return sorted(self.repository.get_military_branches())

    def validate_roster_data(self, data: dict, exclude_id: int = None) -> List[str]:
        """验证退伍军人数据"""
        errors = []

        # 必填字段验证
        if not data.get("name", "").strip():
            errors.append("姓名不能为空")

        if not data.get("id_number", "").strip():
            errors.append("身份证号不能为空")
        else:
            id_number = data["id_number"].strip()
            # 身份证号格式验证
            if len(id_number) not in [15, 18]:
                errors.append("身份证号长度必须是15位或18位")
            elif not re.match(r"^[0-9X]+$", id_number.upper()):
                errors.append("身份证号格式不正确")
            else:
                # 检查身份证号是否重复
                existing = self.repository.get_by_id_number(id_number, exclude_id)
                if existing:
                    errors.append(f"身份证号已存在于 {existing.name} 的记录中")

        if not data.get("county", "").strip():
            errors.append("县（区）不能为空")

        if not data.get("town", "").strip():
            errors.append("镇（街道）不能为空")

        if not data.get("village", "").strip():
            errors.append("村（社区）不能为空")

        return errors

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
            return f"{''.join(title_parts)}退伍军人花名册"
        else:
            return "退伍军人花名册"

    def save_photo(self, uploaded_file, name: str) -> str:
        """保存上传的照片文件，返回 uploads/veteran_roster/xxx.jpg 形式的相对路径，文件操作用绝对路径"""
        try:
            project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            upload_dir = os.path.join(project_root, "uploads", "veteran_roster")
            os.makedirs(upload_dir, exist_ok=True)
            file_extension = uploaded_file.name.split(".")[-1].lower()
            filename = (
                f"{name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{file_extension}"
            )
            abs_file_path = os.path.join(upload_dir, filename)
            with open(abs_file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            rel_path = os.path.relpath(abs_file_path, project_root).replace("\\", "/")
            return rel_path
        except Exception as e:
            raise Exception(f"照片保存失败: {str(e)}")

    def export_to_excel(self, rosters: List[VeteranRoster]) -> bytes:
        """导出退伍军人数据到Excel"""
        try:
            import pandas as pd

            # 构建数据
            data = []
            for roster in rosters:
                enlistment_str = (
                    roster.enlistment_date.strftime("%Y年%m月")
                    if roster.enlistment_date
                    else ""
                )
                discharge_str = (
                    roster.discharge_date.strftime("%Y年%m月")
                    if roster.discharge_date
                    else ""
                )

                data.append(
                    {
                        "序号": roster.serial_number or "",
                        "姓名": roster.name or "",
                        "别名": roster.alias or "",
                        "民族": roster.ethnicity or "",
                        "身份证号": roster.id_number or "",
                        "政治面貌": roster.political_status or "",
                        "文化程度": roster.education_level or "",
                        "户籍地": roster.household_registration or "",
                        "家庭住址": roster.home_address or "",
                        "联系人": roster.contact_person or "",
                        "联系电话": roster.contact_phone or "",
                        "工作单位": roster.work_unit or "",
                        "入伍年月": enlistment_str,
                        "入伍地": roster.enlistment_location or "",
                        "军兵种": roster.military_branch or "",
                        "退役部队": roster.discharge_unit or "",
                        "专业类别": roster.professional_category or "",
                        "专业名称": roster.professional_name or "",
                        "军衔": roster.military_rank or "",
                        "退伍年月": discharge_str,
                        "是否服预备役情况": roster.reserve_service_status or "",
                        "县（区）": roster.county or "",
                        "镇（街道）": roster.town or "",
                        "村（社区）": roster.village or "",
                    }
                )

            df = pd.DataFrame(data)

            # 转换为Excel字节流
            output = io.BytesIO()
            with pd.ExcelWriter(output, engine="openpyxl") as writer:
                df.to_excel(writer, index=False, sheet_name="退伍军人花名册")

            return output.getvalue()

        except ImportError:
            raise Exception("需要安装pandas和openpyxl库才能导出Excel")
        except Exception as e:
            raise Exception(f"导出Excel失败: {str(e)}")

    def import_from_excel(self, uploaded_file) -> Dict[str, int]:
        """从Excel导入退伍军人数据"""
        try:
            import pandas as pd

            df = pd.read_excel(uploaded_file)

            success_count = 0
            error_count = 0
            errors = []

            for index, row in df.iterrows():
                try:
                    # 解析日期
                    enlistment_date = None
                    if pd.notna(row.get("入伍年月")):
                        enlistment_str = str(row["入伍年月"]).strip()
                        if enlistment_str:
                            try:
                                enlistment_date = datetime.strptime(
                                    enlistment_str, "%Y年%m月"
                                ).date()
                            except:
                                pass

                    discharge_date = None
                    if pd.notna(row.get("退伍年月")):
                        discharge_str = str(row["退伍年月"]).strip()
                        if discharge_str:
                            try:
                                discharge_date = datetime.strptime(
                                    discharge_str, "%Y年%m月"
                                ).date()
                            except:
                                pass

                    roster_data = {
                        "serial_number": (
                            int(row["序号"]) if pd.notna(row.get("序号")) else None
                        ),
                        "name": (
                            str(row["姓名"]).strip()
                            if pd.notna(row.get("姓名"))
                            else ""
                        ),
                        "alias": (
                            str(row["别名"]).strip()
                            if pd.notna(row.get("别名"))
                            else ""
                        ),
                        "ethnicity": (
                            str(row["民族"]).strip()
                            if pd.notna(row.get("民族"))
                            else ""
                        ),
                        "id_number": (
                            str(row["身份证号"]).strip()
                            if pd.notna(row.get("身份证号"))
                            else ""
                        ),
                        "political_status": (
                            str(row["政治面貌"]).strip()
                            if pd.notna(row.get("政治面貌"))
                            else ""
                        ),
                        "education_level": (
                            str(row["文化程度"]).strip()
                            if pd.notna(row.get("文化程度"))
                            else ""
                        ),
                        "household_registration": (
                            str(row["户籍地"]).strip()
                            if pd.notna(row.get("户籍地"))
                            else ""
                        ),
                        "home_address": (
                            str(row["家庭住址"]).strip()
                            if pd.notna(row.get("家庭住址"))
                            else ""
                        ),
                        "contact_person": (
                            str(row["联系人"]).strip()
                            if pd.notna(row.get("联系人"))
                            else ""
                        ),
                        "contact_phone": (
                            str(row["联系电话"]).strip()
                            if pd.notna(row.get("联系电话"))
                            else ""
                        ),
                        "work_unit": (
                            str(row["工作单位"]).strip()
                            if pd.notna(row.get("工作单位"))
                            else ""
                        ),
                        "enlistment_date": enlistment_date,
                        "enlistment_location": (
                            str(row["入伍地"]).strip()
                            if pd.notna(row.get("入伍地"))
                            else ""
                        ),
                        "military_branch": (
                            str(row["军兵种"]).strip()
                            if pd.notna(row.get("军兵种"))
                            else ""
                        ),
                        "discharge_unit": (
                            str(row["退役部队"]).strip()
                            if pd.notna(row.get("退役部队"))
                            else ""
                        ),
                        "professional_category": (
                            str(row["专业类别"]).strip()
                            if pd.notna(row.get("专业类别"))
                            else ""
                        ),
                        "professional_name": (
                            str(row["专业名称"]).strip()
                            if pd.notna(row.get("专业名称"))
                            else ""
                        ),
                        "military_rank": (
                            str(row["军衔"]).strip()
                            if pd.notna(row.get("军衔"))
                            else ""
                        ),
                        "discharge_date": discharge_date,
                        "reserve_service_status": (
                            str(row["是否服预备役情况"]).strip()
                            if pd.notna(row.get("是否服预备役情况"))
                            else ""
                        ),
                        "county": (
                            str(row["县（区）"]).strip()
                            if pd.notna(row.get("县（区）"))
                            else ""
                        ),
                        "town": (
                            str(row["镇（街道）"]).strip()
                            if pd.notna(row.get("镇（街道）"))
                            else ""
                        ),
                        "village": (
                            str(row["村（社区）"]).strip()
                            if pd.notna(row.get("村（社区）"))
                            else ""
                        ),
                        "fill_date": date.today(),
                    }

                    # 验证数据
                    validation_errors = self.validate_roster_data(roster_data)
                    if validation_errors:
                        error_count += 1
                        errors.extend(
                            [f"第{index+2}行: {error}" for error in validation_errors]
                        )
                        continue

                    # 创建记录
                    self.create_roster(roster_data)
                    success_count += 1

                except Exception as e:
                    error_count += 1
                    errors.append(f"第{index+2}行: {str(e)}")

            return {
                "success_count": success_count,
                "error_count": error_count,
                "errors": errors,
            }

        except ImportError:
            raise Exception("需要安装pandas和openpyxl库才能导入Excel")
        except Exception as e:
            raise Exception(f"导入Excel失败: {str(e)}")


# 创建全局实例
veteran_roster_service = VeteranRosterService()
