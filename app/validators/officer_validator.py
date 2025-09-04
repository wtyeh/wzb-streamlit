"""
专武干部数据验证模型 - 使用 Pydantic
"""

import re
from datetime import date
from enum import Enum
from typing import Dict, Optional, Tuple

from pydantic import BaseModel, Field, ValidationError, field_validator


class PositionEnum(str, Enum):
    """职务枚举"""

    INSTRUCTOR = "武装部教导员"
    MINISTER = "武装部部长"
    OFFICER = "武装部干事"


class OfficerValidationSchema(BaseModel):
    """专武干部数据验证模式"""

    # 基本信息
    name: str = Field(..., min_length=1, max_length=50, description="姓名")
    birth_date: Optional[date] = Field(None, description="出生年月")
    position: Optional[PositionEnum] = Field(None, description="职务")
    contact: Optional[str] = Field(None, max_length=20, description="联系方式")
    start_date: Optional[date] = Field(None, description="任职时间")

    # 详细信息
    service_experience: Optional[str] = Field(
        None, max_length=1000, description="服役经历"
    )
    training: Optional[str] = Field(None, max_length=1000, description="培训情况")
    qualification: Optional[str] = Field(
        None, max_length=1000, description="资格认证情况"
    )

    # 照片信息
    photo: Optional[str] = Field(None, description="照片路径")

    class Config:
        """Pydantic 配置"""

        use_enum_values = True  # 使用枚举值而不是枚举对象
        validate_assignment = True  # 赋值时验证
        str_strip_whitespace = True  # 自动去除字符串首尾空白

    @field_validator("name")
    @classmethod
    def validate_name(cls, v):
        """验证姓名"""
        if not v or not v.strip():
            raise ValueError("姓名是必填字段")

        # 验证姓名格式（中文字符）
        if not re.match(r"^[\u4e00-\u9fa5]{2,10}$", v.strip()):
            raise ValueError("姓名必须是2-10个中文字符")

        return v.strip()

    @field_validator("contact")
    @classmethod
    def validate_contact(cls, v):
        """验证联系方式"""
        if v is None:
            return v

        v = v.strip()
        if not v:
            return None

        # 验证手机号或固话格式
        mobile_pattern = r"^1[3-9]\d{9}$"  # 手机号
        landline_pattern = r"^\d{3,4}-?\d{7,8}$"  # 固定电话

        if not (re.match(mobile_pattern, v) or re.match(landline_pattern, v)):
            raise ValueError("联系方式格式不正确，请输入正确的手机号或固定电话")

        return v

    @field_validator("birth_date")
    @classmethod
    def validate_birth_date(cls, v):
        """验证出生日期"""
        if v is None:
            return v

        today = date.today()

        # 验证出生日期不能是未来
        if v > today:
            raise ValueError("出生日期不能是未来日期")

        # 验证年龄合理性（假设最小年龄20岁，最大年龄70岁）
        age = today.year - v.year
        if age < 20 or age > 70:
            raise ValueError("出生日期对应的年龄不在合理范围内（20-70岁）")

        return v

    @field_validator("start_date")
    @classmethod
    def validate_start_date(cls, v, info):
        """验证任职时间"""
        if v is None:
            return v

        today = date.today()

        # 验证任职时间不能是未来日期
        if v > today:
            raise ValueError("任职时间不能是未来日期")

        # 如果有出生日期，验证任职时间不能早于出生日期
        if info.data.get("birth_date"):
            birth_date = info.data["birth_date"]
            # 假设最小任职年龄为18岁
            min_start_date = date(
                birth_date.year + 18, birth_date.month, birth_date.day
            )
            if v < min_start_date:
                raise ValueError("任职时间过早，任职年龄不能小于18岁")

        return v


def validate_officer_data_with_pydantic(
    data: dict,
) -> Tuple[Optional[OfficerValidationSchema], Dict[str, str]]:
    """使用 Pydantic 验证专武干部数据，支持中文错误信息

    Args:
        data: 要验证的数据字典

    Returns:
        tuple: (验证后的数据对象或None, 中文错误信息字典)
    """
    try:
        # 创建验证模型实例
        validated_data = OfficerValidationSchema(**data)
        return validated_data, {}
    except ValidationError as e:
        # 使用自定义的中文翻译函数
        chinese_errors = translate_pydantic_errors(e.errors())
        return None, chinese_errors


# 中文字段名映射
FIELD_NAME_MAPPING = {
    "name": "姓名",
    "birth_date": "出生年月",
    "position": "职务",
    "contact": "联系方式",
    "start_date": "任职时间",
    "service_experience": "服役经历",
    "training": "培训情况",
    "qualification": "资格认证情况",
    "photo": "照片",
}


def translate_pydantic_errors(errors: list) -> Dict[str, str]:
    """将Pydantic错误翻译为中文"""
    translated_errors = {}

    for error in errors:
        field_name = error["loc"][0] if error["loc"] else "unknown"
        error_type = error["type"]
        error_msg = error["msg"]

        # 获取中文字段名
        chinese_field_name = FIELD_NAME_MAPPING.get(field_name, field_name)

        # 根据错误类型翻译消息
        if error_type == "missing":
            translated_msg = f"{chinese_field_name}是必填字段"
        elif error_type == "value_error":
            # 处理自定义验证器的错误消息，移除"Value error, "前缀
            if error_msg.startswith("Value error, "):
                translated_msg = error_msg.replace("Value error, ", "")
            else:
                translated_msg = error_msg
        elif "enum" in error_type:
            # 枚举类型错误
            if "position" in field_name.lower():
                translated_msg = f"{chinese_field_name}选择的值无效，请选择有效的职务"
            else:
                translated_msg = f"{chinese_field_name}的值无效，请选择有效选项"
        elif "string_too_short" in error_type:
            limit = error.get("ctx", {}).get("limit_value", 1)
            if field_name == "name":
                translated_msg = f"{chinese_field_name}是必填字段"
            else:
                translated_msg = f"{chinese_field_name}至少需要{limit}个字符"
        elif "string_too_long" in error_type:
            limit = error.get("ctx", {}).get("limit_value", "?")
            translated_msg = f"{chinese_field_name}最多允许{limit}个字符"
        elif "date" in error_type or "datetime" in error_type:
            translated_msg = f"{chinese_field_name}日期格式无效"
        elif "string_pattern_mismatch" in error_type:
            translated_msg = f"{chinese_field_name}格式不正确"
        else:
            # 对于其他错误，检查是否是自定义验证器的错误
            if "Value error," in error_msg:
                # 提取自定义错误消息（去掉"Value error, "前缀）
                custom_msg = error_msg.replace("Value error, ", "")
                translated_msg = custom_msg
            elif error_msg.startswith("Value error"):
                # 处理其他Value error格式
                custom_msg = error_msg.replace("Value error, ", "").replace(
                    "Value error ", ""
                )
                translated_msg = custom_msg
            else:
                # 保持原错误消息并添加字段名
                translated_msg = f"{chinese_field_name}: {error_msg}"

        translated_errors[field_name] = translated_msg

    return translated_errors
