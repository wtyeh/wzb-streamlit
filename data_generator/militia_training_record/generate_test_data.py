"""
民兵军事训练统计表测试数据生成器
"""

import datetime
import os
import random
import sys
from datetime import date, time
from pathlib import Path

from faker import Faker

# Add project root to Python path
try:
    project_root = Path(__file__).parent.parent.parent
except NameError:
    project_root = Path.cwd()

sys.path.insert(0, str(project_root))

from app.database import init_database
from app.services.militia_training_record_service import militia_training_record_service

# Initialize Faker for Chinese data
fake = Faker("zh_CN")


def generate_training_record_data():
    """
    Generates a single militia training record.
    """
    training_date = fake.date_between(start_date="-2y", end_date="today")
    training_time = time(random.randint(8, 17), random.choice([0, 15, 30, 45]))

    training_units = [
        "第一民兵连",
        "第二民兵排",
        "应急通信分队",
        "医疗救护分队",
        "后勤保障分队",
    ]
    training_unit = random.choice(training_units)

    authorized_strength = fake.random_int(min=40, max=50)
    participant_count = fake.random_int(min=30, max=authorized_strength)

    if authorized_strength > 0:
        participation_rate = participant_count / authorized_strength
    else:
        participation_rate = 0

    training_contents = [
        "基础队列训练",
        "轻武器射击",
        "战术基础动作",
        "通信装备操作",
        "战场自救互救",
    ]
    training_content = random.choice(training_contents)

    training_locations = ["镇训练场", "山区靶场", "乡政府大院", "民兵训练基地"]
    training_location = random.choice(training_locations)

    organizer = fake.name()

    remarks_templates = [
        "<h3>训练总结</h3><p>本次训练顺利完成，参训人员热情高涨，但也暴露了部分人员基础不牢的问题。</p>",
        "<h3>考核情况</h3><p>对参训人员进行了理论和实践考核，合格率达到95%。</p>",
        "<h3>存在问题</h3><p>个别民兵因工作原因请假，影响了参训率。</p>",
        None,
    ]
    remarks = random.choice(remarks_templates)

    return {
        "training_date": training_date,
        "training_time": training_time,
        "training_unit": training_unit,
        "authorized_strength": authorized_strength,
        "participants_count": participant_count,
        "participation_rate": participation_rate,
        "training_content": training_content,
        "training_location": training_location,
        "organizer": organizer,
        "remarks": remarks,
    }


def generate_test_data(num_records=50):
    """
    Generates a specified number of test records.
    """
    print(f"🚀 开始生成 {num_records} 条民兵军事训练统计测试数据...")
    init_database()

    success_count = 0
    for i in range(num_records):
        try:
            record_data = generate_training_record_data()
            militia_training_record_service.create_record(record_data)
            success_count += 1
            print(f"✅ 成功生成第 {i+1}/{num_records} 条记录")
        except Exception as e:
            print(f"❌ 生成第 {i+1} 条记录失败: {e}")

    print("\n" + "=" * 60)
    print("🎯 数据生成完成!")
    print(f"✅ 成功生成: {success_count} 条")
    print(f"❌ 生成失败: {num_records - success_count} 条")


if __name__ == "__main__":
    generate_test_data(50)

if __name__ == "__main__":
    generate_test_data(50)
