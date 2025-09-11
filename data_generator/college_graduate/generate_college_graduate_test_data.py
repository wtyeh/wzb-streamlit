"""
适龄大学毕业生兵员潜力摸排花名册测试数据生成器
"""

import random
from datetime import date, datetime

from app.database import get_db_session
from app.models.college_graduate_roster import CollegeGraduateRoster


def generate_test_data():
    """生成测试数据"""

    # 县和镇的数据
    counties_towns = {
        "红河县": ["迤萨镇", "宝华镇", "甲寅镇", "石头寨乡", "浪堤镇"],
        "元阳县": ["南沙镇", "新街镇", "牛角寨镇", "攀枝花乡", "俄扎乡"],
        "建水县": ["临安镇", "面甸镇", "青龙镇", "曲江镇", "岔科镇"],
        "弥勒市": ["弥阳镇", "新哨镇", "虹溪镇", "竹园镇", "东山镇"],
        "泸西县": ["中枢镇", "白水镇", "午街铺镇", "金马镇", "旧城镇"],
    }

    # 姓名数据
    surnames = [
        "张",
        "王",
        "李",
        "赵",
        "陈",
        "刘",
        "杨",
        "黄",
        "周",
        "吴",
        "徐",
        "孙",
        "马",
        "朱",
        "胡",
        "郭",
        "何",
        "高",
        "林",
        "罗",
    ]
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
        "涛",
        "明",
        "超",
        "秀",
        "霞",
        "平",
        "刚",
        "桂",
        "英",
    ]

    # 政治面貌
    political_statuses = ["中共党员", "中共预备党员", "共青团员", "群众"]

    # 民族
    ethnicities = ["汉族", "彝族", "哈尼族", "壮族", "苗族", "回族"]

    # 学历
    education_levels = ["专科", "本科", "硕士", "博士"]

    # 学校名称
    schools = [
        "云南大学",
        "昆明理工大学",
        "云南师范大学",
        "云南农业大学",
        "云南财经大学",
        "红河学院",
        "昆明学院",
        "云南民族大学",
        "西南林业大学",
        "云南中医药大学",
        "华中科技大学",
        "四川大学",
        "重庆大学",
        "西安交通大学",
        "北京理工大学",
    ]

    # 参军意愿调查内容模板
    military_intention_templates = [
        "<p>本人对参军服役有<strong>强烈意愿</strong>，希望能够在部队锻炼自己，为国防建设贡献力量。身体健康，无不良嗜好，家庭支持参军。</p>",
        "<p>对参军入伍持<strong>积极态度</strong>，认为军队是一个能够锻炼意志品质的好地方。专业所学与军队需求相匹配，愿意服从组织安排。</p>",
        "<p>有参军意愿，但需要考虑家庭因素。父母年迈需要照顾，希望能够就近服役。对军队生活有一定了解和准备。</p>",
        "<p><strong>非常愿意</strong>参军报国，从小就有军人梦想。体能素质良好，在校期间积极参加军训和体育锻炼。</p>",
        "<p>对参军服役有兴趣，希望能够通过军队平台提升个人能力。专业技能可以在军队得到应用和发展。</p>",
    ]

    test_data = []

    for i in range(50):  # 生成50条测试数据
        # 随机选择县镇
        county = random.choice(list(counties_towns.keys()))
        town = random.choice(counties_towns[county])

        # 生成姓名
        surname = random.choice(surnames)
        given_name = random.choice(given_names)
        if random.random() > 0.5:  # 50%概率添加第二个字
            given_name += random.choice(given_names)
        name = surname + given_name

        # 生成身份证号（简化版，仅用于测试）
        id_number = f"5325{random.randint(10, 99)}{random.randint(1995, 2003):04d}{random.randint(1, 12):02d}{random.randint(1, 28):02d}{random.randint(100, 999):03d}{random.randint(0, 9)}"

        # 生成其他信息
        political_status = random.choice(political_statuses)
        ethnicity = random.choice(ethnicities)
        education_level = random.choice(education_levels)
        school_name = random.choice(schools)

        # 生成地址
        home_address = f"{county}{town}{random.choice(['东村', '西村', '南村', '北村', '中心村'])}{random.randint(1, 100)}号"

        # 生成电话
        contact_phone = f"1{random.randint(30, 89)}{random.randint(10000000, 99999999)}"
        if random.random() > 0.7:  # 30%概率添加家庭电话
            contact_phone += (
                f"，{random.randint(871, 876)}-{random.randint(1000000, 9999999)}"
            )

        # 参军意愿调查
        military_intention_survey = random.choice(military_intention_templates)

        # 年月
        year = random.choice([2024, 2025])
        month = random.randint(1, 12)

        roster = CollegeGraduateRoster(
            name=name,
            id_number=id_number,
            political_status=political_status,
            ethnicity=ethnicity,
            education_level=education_level,
            school_name=school_name,
            home_address=home_address,
            contact_phone=contact_phone,
            military_intention_survey=military_intention_survey,
            county=county,
            town=town,
            year=year,
            month=month,
        )

        test_data.append(roster)

    return test_data


def main():
    """主函数"""
    print("开始生成适龄大学毕业生兵员潜力摸排花名册测试数据...")

    try:
        test_data = generate_test_data()

        with get_db_session() as session:
            # 清空现有数据（可选）
            # session.query(CollegeGraduateRoster).delete()

            # 添加测试数据
            session.add_all(test_data)
            session.commit()

        print(f"✅ 成功生成并插入了 {len(test_data)} 条测试数据")

        # 显示一些统计信息
        with get_db_session() as session:
            total_count = session.query(CollegeGraduateRoster).count()
            counties = session.query(CollegeGraduateRoster.county).distinct().all()
            print(f"📊 数据库中总记录数: {total_count}")
            print(f"📍 涉及县区: {[county[0] for county in counties]}")

    except Exception as e:
        print(f"❌ 生成测试数据时发生错误: {str(e)}")


if __name__ == "__main__":
    main()
