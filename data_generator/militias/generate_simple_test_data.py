"""
生成简单的基干民兵测试数据（10条）
用于快速测试，不生成头像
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
    """
    生成简单的民兵数据（不包含头像）
    """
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

    # 生成基本信息
    name = fake.name()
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

    # 生成训练记录
    training_record = f"{name}同志于{enlist_date.year}年{enlist_date.month}月入伍，在{unit}担任{position}，专业特长为{specialty}。在{service_years}年的服役期间，积极参与各类军事训练，表现优秀。"

    return {
        "name": name,
        "birth_date": birth_date,
        "id_number": id_number,
        "position": position,
        "unit": unit,
        "contact": contact,
        "address": address,
        "enlist_date": enlist_date,
        "service_years": service_years,
        "specialty": specialty,
        "training_record": training_record,
    }


def generate_simple_test_data():
    """
    生成10条简单的基干民兵测试数据
    """
    print("开始生成10条简单的基干民兵测试数据...")
    print("=" * 50)

    success_count = 0
    failed_count = 0

    for i in range(1, 11):
        try:
            print(f"\n正在生成第 {i} 条数据...")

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
            continue

    # 输出最终统计
    print("\n" + "=" * 50)
    print("数据生成完成!")
    print("=" * 50)
    print(f"总计请求: 10 条")
    print(f"成功生成: {success_count} 条")
    print(f"生成失败: {failed_count} 条")
    print(f"成功率: {(success_count/10)*100:.1f}%")
    print("=" * 50)

    if success_count >= 8:
        print("恭喜！数据生成非常成功！")
    elif success_count >= 5:
        print("数据生成基本成功！")
    else:
        print("生成过程中遇到较多问题，请检查错误信息。")

    return success_count, failed_count


if __name__ == "__main__":
    try:
        print("【基干民兵简单测试数据生成器】")
        print("本程序将生成10条基干民兵测试数据（不含头像）")
        print("预计需要10-20秒时间...")

        # 执行生成
        success_count, failed_count = generate_simple_test_data()

        # 最终结果
        if success_count > 0:
            print(f"\n任务完成！成功生成了 {success_count} 条基干民兵测试数据！")
            print("现在您可以在基干民兵管理页面中查看这些数据了。")
        else:
            print("\n很遗憾，没有成功生成任何数据。")
            print("请检查上述错误信息并修复问题后重试。")

    except KeyboardInterrupt:
        print("\n用户手动中断了生成过程")
        print("已生成的数据仍然保存在数据库中")
    except Exception as e:
        print(f"\n程序运行时发生严重错误: {str(e)}")
        import traceback

        traceback.print_exc()
        print("请将错误信息反馈给开发人员")
