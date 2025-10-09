"""
通用模型字段验证器
"""

from sqlalchemy.orm import validates


# 姓名验证
def validate_name(value, min_length=1, allow_empty=False):
    if not allow_empty and (not value or not value.strip()):
        raise ValueError("姓名不能为空")
    if min_length > 1 and value and len(value.strip()) < min_length:
        raise ValueError(f"姓名长度不能少于{min_length}个字符")
    return value.strip() if value else value


# 非空验证
def validate_required(value, field_name):
    if not value or not value.strip():
        raise ValueError(f"{field_name}不能为空")
    return value.strip()


# 字段最小长度验证
def validate_field_min_length(value, field_name, min_length):
    if value:
        value = value.strip()
        if len(value) < min_length:
            raise ValueError(f"{field_name}长度不能少于{min_length}个字符")
        return value
    return value


# 字段长度验证
def validate_field_max_length(value, field_name, max_length):
    if len(value.strip()) > max_length:
        raise ValueError(f"{field_name}长度不能超过{max_length}个字符")
    return value.strip()


# 综合非空及长度验证
def validate_required_and_field_max_length(value, field_name, max_length):
    if value is None:
        raise ValueError(f"{field_name}不能为空")
    value = str(value).strip()
    if not value:
        raise ValueError(f"{field_name}不能为空")
    if len(value) > max_length:
        raise ValueError(f"{field_name}长度不能超过{max_length}个字符")
    return value


# 联系电话验证
def validate_contact_phone(value):
    if value:
        cleaned = (
            value.replace("-", "").replace(" ", "").replace("(", "").replace(")", "")
        )
        if not cleaned.isdigit():
            raise ValueError("联系电话格式不正确")
    return value


# 身份证号验证
def validate_id_number(value, allowed_lengths=(15, 18)):
    """
    验证身份证号（支持15位和18位中国身份证号），自动去除首尾空格。
    返回None表示未填写。
    """
    if value:
        value = value.strip()
        if len(value) not in allowed_lengths:
            raise ValueError(
                f"身份证号长度必须是{'或'.join(map(str, allowed_lengths))}位"
            )
        # 可扩展：可加正则校验合法性
        return value
    return None


# 非空字符串验证
def validate_not_empty(value, field_name):
    if not value or not value.strip():
        raise ValueError(f"{field_name}不能为空")
    return value.strip()


# 数量验证
def validate_quantity(value):
    if value is None:
        raise ValueError("数量不能为空")
    if value < 0:
        raise ValueError("数量不能为负数")
    return value


# 联系电话验证（允许多个号码，用分隔符分开）
def validate_contact_phone(self, key, value, field_name="联系电话"):
    """验证联系电话"""
    if (
        value
        and not value.replace("-", "")
        .replace(" ", "")
        .replace("(", "")
        .replace(")", "")
        .isdigit()
    ):
        raise ValueError(f"{field_name}格式不正确")
    return value


# 年度验证
def validate_year(value, min_year=2000, max_year=2100):
    if value and (value < min_year or value > max_year):
        raise ValueError(f"年度必须在{min_year}-{max_year}之间")
    return value


# 通用年度范围验证
def validate_year_range(value, min_year, max_year, field_name="年度"):
    if value is not None:
        if value < min_year or value > max_year:
            raise ValueError(f"{field_name}必须在{min_year}-{max_year}之间")
    return value


# 月份验证
def validate_month(value):
    if value and (value < 1 or value > 12):
        raise ValueError("月份必须在1-12之间")
    return value


def validate_week(self, key, week):
    """验证周数"""
    if week is None:
        raise ValueError("周数不能为空")
    if week < 1 or week > 5:
        raise ValueError("周数必须在1-5之间")
    return week


# 最小值
def validate_non_negative_integer(value, min_value=0, field_name="数值"):
    if value is not None and value < min_value:
        raise ValueError(f"{field_name}不能小于{min_value}")
    return value
