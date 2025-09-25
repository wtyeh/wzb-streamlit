"""
民兵数据验证模型 - 使用 Pydantic 和 pydantic-i18n
"""

import re
from datetime import date
from enum import Enum
from typing import Dict, Optional, Tuple

from pydantic import BaseModel, Field, ValidationError, field_validator


class GenderEnum(str, Enum):
    """性别枚举"""

    MALE = "男"
    FEMALE = "女"


class PoliticalStatusEnum(str, Enum):
    """政治面貌枚举"""

    CCP_MEMBER = "中共党员"
    CCP_PROBATIONARY = "中共预备党员"
    CYL_MEMBER = "共青团员"
    CDL_MEMBER = "民革党员"
    CDNCA_MEMBER = "民盟盟员"
    CDCA_MEMBER = "民建会员"
    CAPD_MEMBER = "民进会员"
    PEASANTS_WORKERS = "农工党党员"
    ZFGD_MEMBER = "致公党党员"
    JSAN_MEMBER = "九三学社社员"
    STLC_MEMBER = "台盟盟员"
    MASSES = "群众"


class EducationLevelEnum(str, Enum):
    """文化程度枚举"""

    PRIMARY = "小学"
    JUNIOR_HIGH = "初中"
    SENIOR_HIGH = "高中"
    TECHNICAL_SECONDARY = "中专"
    COLLEGE = "大专"
    BACHELOR = "本科"
    MASTER = "硕士"
    DOCTORATE = "博士"


class PositionEnum(str, Enum):
    """部职别枚举"""

    COMPANY_COMMANDER = "连长"
    DEPUTY_COMPANY_COMMANDER = "副连长"
    PLATOON_LEADER = "排长"
    DEPUTY_PLATOON_LEADER = "副排长"
    SQUAD_LEADER = "班长"
    DEPUTY_SQUAD_LEADER = "副班长"
    SOLDIER = "战士"
    COOK = "炊事员"
    MEDIC = "卫生员"
    SIGNALER = "通讯员"
    DRIVER = "驾驶员"


class MilitiaValidationSchema(BaseModel):
    """基干民兵数据验证模式"""

    # 基本信息
    name: str = Field(..., min_length=1, max_length=50, description="姓名")
    birth_date: Optional[date] = Field(None, description="出生年月")
    id_number: Optional[str] = Field(None, description="身份证号")
    gender: Optional[GenderEnum] = Field(None, description="性别")
    political_status: Optional[PoliticalStatusEnum] = Field(
        None, description="政治面貌"
    )
    education_level: Optional[EducationLevelEnum] = Field(None, description="文化程度")

    # 联系信息
    contact: Optional[str] = Field(None, max_length=20, description="联系方式")
    address: Optional[str] = Field(None, max_length=200, description="家庭住址")

    # 军事信息
    position: Optional[PositionEnum] = Field(None, description="部职别")
    unit: Optional[str] = Field(None, max_length=100, description="所在单位")
    enlist_date: Optional[date] = Field(None, description="入伍时间")
    service_years: Optional[int] = Field(None, ge=0, le=50, description="服役年限")

    # 状态信息
    is_veteran: Optional[bool] = Field(False, description="是否退伍军人")
    has_military_training: Optional[bool] = Field(False, description="是否参加军事训练")
    is_professional_match: Optional[bool] = Field(False, description="是否专业对口")

    # 详细信息
    specialty: Optional[str] = Field(None, max_length=500, description="专业特长")
    training_record: Optional[str] = Field(
        None, max_length=1000, description="训练记录"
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

    @field_validator("id_number")
    @classmethod
    def validate_id_number(cls, v):
        """验证身份证号"""
        if v is None:
            return v

        v = v.strip()
        if not v:
            return None

        # 验证身份证号长度
        if len(v) not in [15, 18]:
            raise ValueError("身份证号必须是15位或18位")

        # 验证身份证号格式
        if len(v) == 18:
            # 18位身份证号验证
            if not re.match(r"^\d{17}[\dXx]$", v):
                raise ValueError("身份证号格式不正确")
        elif len(v) == 15:
            # 15位身份证号验证
            if not re.match(r"^\d{15}$", v):
                raise ValueError("身份证号格式不正确")
        return v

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

        # 验证年龄合理性（假设最小年龄18岁，最大年龄80岁）
        age = today.year - v.year
        if age < 16 or age > 80:
            raise ValueError("出生日期对应的年龄不在合理范围内（16-80岁）")

        return v

    @field_validator("enlist_date")
    @classmethod
    def validate_enlist_date(cls, v, info):
        """验证入伍时间"""
        if v is None:
            return v

        today = date.today()

        # 验证入伍时间不能是未来日期
        if v > today:
            raise ValueError("入伍时间不能是未来日期")

        # 如果有出生日期，验证入伍时间不能早于出生日期
        if info.data.get("birth_date"):
            birth_date = info.data["birth_date"]
            # 假设最小入伍年龄为16岁
            min_enlist_date = date(
                birth_date.year + 16, birth_date.month, birth_date.day
            )
            if v < min_enlist_date:
                raise ValueError("入伍时间过早，入伍年龄不能小于16岁")

        return v

    @field_validator("service_years")
    @classmethod
    def validate_service_years(cls, v):
        """验证服役年限"""
        if v is None:
            return v

        # 如果是字符串，去掉首尾空白并尝试解析为整数
        if isinstance(v, str):
            s = v.strip()
            if not s:
                return None
            if not s.isdigit():
                raise ValueError("服役年限必须是数字")
            v_int = int(s)
        # 如果已经是整数，直接使用
        elif isinstance(v, int):
            v_int = v
        else:
            # 尝试通过 int() 转换（兼容 float 等可转类型）
            try:
                v_int = int(v)
            except Exception:
                raise ValueError("服役年限必须是数字")

        if v_int < 0 or v_int > 50:
            raise ValueError("服役年限必须是0-50之间的整数")

        return v

    @field_validator("unit")
    @classmethod
    def validate_unit(cls, v):
        """验证所在单位"""
        if v is None:
            return v

        v = v.strip()
        if not v:
            return None

        # 验证单位名称长度和格式
        if len(v) < 2 or len(v) > 100:
            raise ValueError("单位名称长度必须在2-100字符之间")

        return v


def validate_militia_data_with_pydantic(
    data: dict,
) -> Tuple[Optional[MilitiaValidationSchema], Dict[str, str]]:
    """使用 Pydantic 验证民兵数据，支持中文错误信息

    Args:
        data: 要验证的数据字典

    Returns:
        tuple: (验证后的数据对象或None, 中文错误信息字典)
    """
    try:
        # 创建验证模型实例
        validated_data = MilitiaValidationSchema(**data)
        return validated_data, {}
    except ValidationError as e:
        # 使用自定义的中文翻译函数
        chinese_errors = translate_pydantic_errors(e.errors())
        return None, chinese_errors


# 中文字段名映射
FIELD_NAME_MAPPING = {
    "name": "姓名",
    "birth_date": "出生年月",
    "id_number": "身份证号",
    "gender": "性别",
    "political_status": "政治面貌",
    "education_level": "文化程度",
    "contact": "联系方式",
    "address": "家庭住址",
    "position": "部职别",
    "unit": "所在单位",
    "enlist_date": "入伍时间",
    "service_years": "服役年限",
    "is_veteran": "是否退伍军人",
    "has_military_training": "是否参加军事训练",
    "is_professional_match": "是否专业对口",
    "specialty": "专业特长",
    "training_record": "训练记录",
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
            if "gender" in field_name.lower():
                translated_msg = f'{chinese_field_name}只能选择"男"或"女"'
            elif "political_status" in field_name.lower():
                translated_msg = (
                    f"{chinese_field_name}选择的值无效，请选择有效的政治面貌"
                )
            elif "education_level" in field_name.lower():
                translated_msg = (
                    f"{chinese_field_name}选择的值无效，请选择有效的教育程度"
                )
            elif "position" in field_name.lower():
                translated_msg = f"{chinese_field_name}选择的值无效，请选择有效的职务"
            else:
                translated_msg = f"{chinese_field_name}的值无效，请选择有效选项"
        elif "string_too_short" in error_type:
            limit = error.get("ctx", {}).get("limit_value", 1)
            if field_name == "name":
                translated_msg = f"{chinese_field_name}是必填字段"
            elif field_name == "id_number":
                translated_msg = f"{chinese_field_name}必须是15位或18位"
            else:
                translated_msg = f"{chinese_field_name}至少需要{limit}个字符"
        elif "string_too_long" in error_type:
            limit = error.get("ctx", {}).get("limit_value", "?")
            if field_name == "id_number":
                translated_msg = f"{chinese_field_name}必须是15位或18位"
            else:
                translated_msg = f"{chinese_field_name}最多允许{limit}个字符"
        elif "greater_than_equal" in error_type:
            limit = error.get("ctx", {}).get("limit_value", "0")
            translated_msg = f"{chinese_field_name}必须大于或等于{limit}"
        elif "less_than_equal" in error_type:
            limit = error.get("ctx", {}).get("limit_value", "?")
            translated_msg = f"{chinese_field_name}必须小于或等于{limit}"
        elif "date" in error_type or "datetime" in error_type:
            translated_msg = f"{chinese_field_name}日期格式无效"
        elif "int_parsing" in error_type:
            translated_msg = f"{chinese_field_name}必须是有效的整数"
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
