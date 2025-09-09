"""
年度参训民兵花名册测试数据生成器
"""

import os
import random
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# 试图导入faker
try:
    from faker import Faker

    FAKER_AVAILABLE = True
    fake = Faker("zh_CN")
except ImportError:
    FAKER_AVAILABLE = False

from app.database import init_database
from app.services.annual_training_roster_service import annual_training_roster_service


def generate_id_number():
    """生成随机身份证号"""
    # 地区代码（前6位）
    area_codes = [
        "110101",  # 北京东城
        "110102",  # 北京西城
        "120101",  # 天津和平
        "130101",  # 石家庄长安
        "140101",  # 太原小店
        "210101",  # 沈阳和平
        "220101",  # 长春南关
        "230101",  # 哈尔滨道里
        "310101",  # 上海黄浦
        "320101",  # 南京玄武
        "330101",  # 杭州上城
        "340101",  # 合肥瑶海
        "350101",  # 福州鼓楼
        "360101",  # 南昌东湖
        "370101",  # 济南历下
        "410101",  # 郑州中原
        "420101",  # 武汉江岸
        "430101",  # 长沙芙蓉
        "440101",  # 广州荔湾
        "450101",  # 南宁兴宁
        "500101",  # 重庆万州
        "510101",  # 成都锦江
        "520101",  # 贵阳南明
        "530101",  # 昆明五华
        "610101",  # 西安新城
    ]

    area_code = random.choice(area_codes)

    # 出生日期（8位）
    birth_year = random.randint(1974, 1999)
    birth_month = random.randint(1, 12)
    birth_day = random.randint(1, 28)
    birth_date = f"{birth_year:04d}{birth_month:02d}{birth_day:02d}"

    # 顺序码（3位）
    sequence = f"{random.randint(1, 999):03d}"

    # 前17位
    id_17 = area_code + birth_date + sequence

    # 计算校验码
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_codes = ["1", "0", "X", "9", "8", "7", "6", "5", "4", "3", "2"]

    sum_val = sum(int(id_17[i]) * weights[i] for i in range(17))
    check_code = check_codes[sum_val % 11]

    return id_17 + check_code


def create_annual_training_test_data(count=60):
    """创建年度参训民兵花名册测试数据"""
    print(f"开始创建 {count} 条年度参训民兵花名册测试数据...")

    if not FAKER_AVAILABLE:
        print("⚠️ Faker库未安装，将使用固定数据生成")

    # 预定义选项
    genders = ["男", "女"]
    political_statuses = [
        "中共党员",
        "中共预备党员",
        "共青团员",
        "群众",
        "民革党员",
        "民盟盟员",
    ]
    ethnicities = ["汉族", "回族", "蒙古族", "藏族", "维吾尔族", "苗族", "彝族", "壮族"]
    education_levels = ["小学", "初中", "高中", "中专", "大专", "本科", "硕士"]
    positions = [
        "民兵连长",
        "民兵副连长",
        "民兵排长",
        "民兵副排长",
        "民兵班长",
        "民兵副班长",
        "民兵战士",
        "通信员",
        "卫生员",
        "炊事员",
    ]
    training_years = [2022, 2023, 2024]
    training_units = [
        "某县人武部",
        "某市民兵训练基地",
        "第一训练营",
        "第二训练营",
        "专业技能训练中心",
        "某军分区训练基地",
        "某预备役团训练基地",
    ]
    training_locations = [
        "某军分区训练基地",
        "某县民兵训练场",
        "某市体育中心",
        "某部队营区",
        "某训练中心",
        "某野外训练场",
    ]
    training_contents = [
        "军事基础训练",
        "专业技能训练",
        "应急救援训练",
        "通信保障训练",
        "医疗救护训练",
        "工程抢修训练",
        "综合演练",
        "理论学习",
        "体能训练",
        "装备使用训练",
    ]
    training_results = ["优秀", "良好", "合格", "不合格"]
    work_units = [
        "某县农业局",
        "某市交通运输局",
        "某区教育局",
        "某镇人民政府",
        "某村委会",
        "某有限公司",
        "某制造厂",
        "某医院",
        "某学校",
        "个体经营",
    ]
    work_positions = [
        "科长",
        "副科长",
        "主任科员",
        "科员",
        "干事",
        "主任",
        "副主任",
        "经理",
        "主管",
        "职员",
        "工人",
        "教师",
        "医生",
        "护士",
        "司机",
    ]
    militia_units = [
        "第一民兵连",
        "第二民兵连",
        "第三民兵连",
        "应急民兵营",
        "通信保障民兵分队",
        "医疗救护民兵分队",
        "工程抢修民兵分队",
    ]

    success_count = 0

    for i in range(count):
        try:
            # 生成姓名
            if FAKER_AVAILABLE:
                name = fake.name()
            else:
                surnames = ["王", "李", "张", "刘", "陈", "杨", "赵", "黄", "周", "吴"]
                given_names = [
                    "伟",
                    "芳",
                    "娜",
                    "敏",
                    "静",
                    "丽",
                    "强",
                    "磊",
                    "军",
                    "洋",
                    "勇",
                    "艳",
                    "杰",
                    "峰",
                    "涛",
                ]
                name = random.choice(surnames) + random.choice(given_names)
                if random.random() > 0.7:  # 30%概率是双字名
                    name += random.choice(given_names)

            # 生成出生日期 (25-50岁)
            birth_year = random.randint(1974, 1999)
            birth_month = random.randint(1, 12)
            birth_day = random.randint(1, 28)
            birth_date = date(birth_year, birth_month, birth_day)

            # 生成性别
            gender = random.choice(genders)

            # 生成身份证号
            id_number = generate_id_number()

            # 生成联系电话
            if FAKER_AVAILABLE:
                contact_phone = fake.phone_number()
            else:
                contact_phone = f"1{random.choice(['3', '5', '8', '7'])}{random.randint(100000000, 999999999)}"

            # 生成家庭住址
            if FAKER_AVAILABLE:
                address = fake.address()
            else:
                provinces = ["某省", "某市", "某区"]
                streets = ["某街道", "某路", "某小区"]
                address = (
                    random.choice(provinces)
                    + random.choice(streets)
                    + f"{random.randint(1, 200)}号"
                )

            # 选择训练信息
            training_year = random.choice(training_years)
            training_unit = random.choice(training_units)
            training_location = random.choice(training_locations)
            training_content = random.choice(training_contents)
            training_result = random.choice(training_results)
            is_qualified = training_result in ["优秀", "良好", "合格"]

            # 生成训练日期
            training_start_month = random.randint(3, 10)  # 3-10月训练较多
            training_start_day = random.randint(1, 28)
            training_start_date = date(
                training_year, training_start_month, training_start_day
            )

            # 训练天数 7-30天
            training_days = random.choice([7, 10, 14, 15, 20, 21, 28, 30])
            training_end_date = training_start_date + timedelta(days=training_days - 1)

            # 其他信息
            position = random.choice(positions)
            political_status = random.choice(political_statuses)
            ethnicity = random.choice(ethnicities)
            education_level = random.choice(education_levels)
            work_unit = random.choice(work_units)
            work_position = random.choice(work_positions)
            militia_unit = random.choice(militia_units)

            # 构建数据
            roster_data = {
                "name": name,
                "position": position,
                "id_number": id_number,
                "gender": gender,
                "birth_date": birth_date,
                "ethnicity": ethnicity,
                "political_status": political_status,
                "education_level": education_level,
                "work_unit": work_unit,
                "work_position": work_position,
                "address": address,
                "contact_phone": contact_phone,
                "training_year": training_year,
                "training_unit": training_unit,
                "training_start_date": training_start_date,
                "training_end_date": training_end_date,
                "training_days": training_days,
                "training_location": training_location,
                "training_content": training_content,
                "training_result": training_result,
                "is_qualified": is_qualified,
                "militia_unit": militia_unit,
                "unit_filter": training_unit,
                "year": training_year,
            }

            # 创建记录
            new_roster = annual_training_roster_service.create_roster(roster_data)
            success_count += 1
            print(
                f"✅ 成功创建第 {success_count} 条记录: {name} - {training_year}年度训练"
            )

        except Exception as e:
            print(f"❌ 创建第 {i+1} 条记录时发生错误: {str(e)}")

    print(f"\n🎉 测试数据生成完成！")
    print(f"📊 成功创建: {success_count} 条记录")
    print(f"❌ 创建失败: {count - success_count} 条记录")


if __name__ == "__main__":
    # 初始化数据库
    init_database()

    # 生成测试数据
    create_annual_training_test_data(60)
