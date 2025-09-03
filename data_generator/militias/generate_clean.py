"""
生成基干民兵测试数据（无Emoji版本）
"""

import random
import sys
from datetime import date, datetime
from pathlib import Path

from faker import Faker

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

# 导入项目模块
from app.services.militia_service import militia_service

# 初始化Faker，使用中文
fake = Faker("zh_CN")


def generate_simple_militia_data() -> dict:
    """生成简单的民兵数据"""
    # 部职别列表
    positions = [
        "连长",
        "副连长",
        "排长",
        "副排长",
        "班长",
        "副班长",
        "战士",
        "炊事员",
        "卫生员",
        "通讯员",
        "驾驶员",
    ]

    # 单位列表
    units = [
        "第一民兵连",
        "第二民兵连",
        "第三民兵连",
        "第四民兵连",
        "第五民兵连",
        "机枪排",
        "迫击炮排",
        "通讯排",
        "工兵排",
        "后勤排",
    ]

    # 专业特长列表
    specialties = [
        "步枪射击",
        "机枪操作",
        "迫击炮操作",
        "通讯技术",
        "医疗救护",
        "工程爆破",
        "车辆驾驶",
        "侦察技能",
        "狙击技术",
        "野战炊事",
    ]

    # 性别列表
    genders = ["男", "女"]

    # 政治面貌列表
    political_statuses = [
        "中共党员",
        "中共预备党员",
        "共青团员",
        "群众",
    ]

    # 文化程度列表
    education_levels = [
        "初中",
        "高中",
        "中专",
        "大专",
        "本科",
    ]

    # 生成基本信息
    name = fake.name()
    gender = random.choice(genders)
    political_status = random.choice(political_statuses)
    education_level = random.choice(education_levels)
    position = random.choice(positions)
    unit = random.choice(units)

    # 生成日期
    birth_date = fake.date_of_birth(minimum_age=18, maximum_age=45)
    enlist_date = fake.date_between(start_date="-5y", end_date="today")

    # 计算服役年限 - 确保不为负数
    service_years = max(1, 2024 - enlist_date.year)

    # 生成其他信息
    contact = fake.phone_number()
    address = fake.address()
    id_number = fake.ssn()
    specialty = random.choice(specialties)

    # 生成布尔值字段
    is_veteran = random.choice([True, False])
    has_military_training = random.choice([True, False])
    is_professional_match = random.choice([True, False])

    # 生成训练记录
    training_record = f"{name}同志于{enlist_date.year}年{enlist_date.month}月入伍，在{unit}担任{position}，专业特长为{specialty}。在{service_years}年的服役期间，积极参与各类军事训练，表现优秀。"

    return {
        "name": name,
        "birth_date": birth_date,
        "id_number": id_number,
        "gender": gender,
        "political_status": political_status,
        "education_level": education_level,
        "is_veteran": is_veteran,
        "has_military_training": has_military_training,
        "is_professional_match": is_professional_match,
        "position": position,
        "unit": unit,
        "contact": contact,
        "address": address,
        "enlist_date": enlist_date,
        "service_years": service_years,
        "specialty": specialty,
        "training_record": training_record,
    }


def generate_10_militias():
    """生成10条基干民兵测试数据"""
    print("开始生成10条基干民兵测试数据...")
    print("=" * 50)

    success_count = 0
    failed_count = 0

    for i in range(1, 11):
        try:
            print(f"正在生成第 {i} 条数据...")

            # 生成民兵数据
            militia_data = generate_simple_militia_data()

            # 验证数据
            errors = militia_service.validate_militia_data(militia_data)
            if errors:
                print(f"数据验证失败: {', '.join(errors)}")
                failed_count += 1
                continue

            # 保存到数据库
            new_militia = militia_service.create_militia(militia_data)

            success_count += 1
            print(
                f"成功生成: {new_militia.name} ({new_militia.position}) - {new_militia.unit} - ID: {new_militia.id}"
            )

        except Exception as e:
            print(f"第{i}条数据生成失败: {str(e)}")
            failed_count += 1

    # 输出统计
    print("\n" + "=" * 50)
    print("数据生成完成!")
    print(f"总计: 10 条")
    print(f"成功: {success_count} 条")
    print(f"失败: {failed_count} 条")
    print(f"成功率: {(success_count/10)*100:.1f}%")
    print("=" * 50)

    return success_count, failed_count


if __name__ == "__main__":
    try:
        print("基干民兵数据生成器 (v2)")
        print("正在生成10条测试数据...")

        success_count, failed_count = generate_10_militias()

        if success_count > 0:
            print(f"\n任务完成！成功生成了 {success_count} 条数据")
        else:
            print("未生成任何数据，请检查错误信息")

    except Exception as e:
        print(f"程序出错: {str(e)}")
        import traceback

        traceback.print_exc()
