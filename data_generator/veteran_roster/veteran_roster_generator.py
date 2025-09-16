"""
退伍军人花名册测试数据生成器
"""

import random
from datetime import date, timedelta

from app.models.veteran_roster import VeteranRoster
from app.services.veteran_roster_service import veteran_roster_service


class VeteranRosterDataGenerator:
    """退伍军人花名册数据生成器"""

    def __init__(self):
        self.service = veteran_roster_service

        # 基础数据
        self.surnames = [
            "张",
            "王",
            "李",
            "赵",
            "刘",
            "陈",
            "杨",
            "黄",
            "周",
            "吴",
            "徐",
            "孙",
            "胡",
            "朱",
            "高",
            "林",
            "何",
            "郭",
            "马",
            "罗",
        ]
        self.given_names = [
            "伟",
            "芳",
            "娜",
            "秀英",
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
            "秀兰",
            "霞",
            "平",
        ]
        self.aliases = ["小", "阿", "老", "", "", ""]  # 大部分人没有别名

        self.ethnicities = [
            "汉族",
            "回族",
            "蒙古族",
            "藏族",
            "维吾尔族",
            "苗族",
            "彝族",
            "壮族",
        ]

        self.political_statuses = ["中共党员", "中共预备党员", "共青团员", "群众"]

        self.education_levels = ["初中", "高中", "中专", "大专", "本科", "硕士"]

        self.military_branches = [
            "陆军",
            "海军",
            "空军",
            "火箭军",
            "战略支援部队",
            "武警部队",
        ]

        self.ranks = [
            "列兵",
            "上等兵",
            "下士",
            "中士",
            "上士",
            "四级军士长",
            "三级军士长",
            "二级军士长",
            "一级军士长",
            "少尉",
            "中尉",
            "上尉",
            "少校",
            "中校",
        ]

        self.professional_categories = [
            "步兵",
            "炮兵",
            "装甲兵",
            "工程兵",
            "通信兵",
            "防化兵",
            "汽车兵",
            "卫生兵",
            "侦察兵",
            "特种兵",
        ]

        self.professional_names = [
            "班长",
            "副班长",
            "射手",
            "驾驶员",
            "通信员",
            "卫生员",
            "炊事员",
            "文书",
            "司务长",
            "军械员",
        ]

        self.reserve_statuses = ["在服预备役", "未服预备役", "已退出预备役"]

        self.counties = ["高新区", "雨花区", "芙蓉区", "开福区", "岳麓区", "天心区"]
        self.towns = [
            "洋湖街道",
            "坡子街街道",
            "雅塘村街道",
            "金星街道",
            "望城坡街道",
            "咸嘉湖街道",
        ]
        self.villages = [
            "洋湖社区",
            "坡子街社区",
            "雅塘村社区",
            "金星社区",
            "望城坡社区",
            "咸嘉湖社区",
        ]

    def generate_name(self):
        """生成姓名"""
        surname = random.choice(self.surnames)
        given_name = random.choice(self.given_names)
        return f"{surname}{given_name}"

    def generate_alias(self, name):
        """生成别名"""
        alias_prefix = random.choice(self.aliases)
        if alias_prefix:
            return f"{alias_prefix}{name[-1:]}"
        return ""

    def generate_id_number(self):
        """生成身份证号"""
        # 简单生成18位身份证号
        area_code = "430100"  # 长沙市
        birth_year = random.randint(1970, 2000)
        birth_month = random.randint(1, 12)
        birth_day = random.randint(1, 28)
        sequence = random.randint(100, 999)

        id_17 = f"{area_code}{birth_year:04d}{birth_month:02d}{birth_day:02d}{sequence}"

        # 计算校验码
        factors = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
        checksum = sum(int(id_17[i]) * factors[i] for i in range(17)) % 11
        check_codes = ["1", "0", "X", "9", "8", "7", "6", "5", "4", "3", "2"]

        return id_17 + check_codes[checksum]

    def generate_address(self, county, town, village):
        """生成地址"""
        street_number = random.randint(1, 999)
        building = random.randint(1, 30)
        unit = random.randint(1, 6)
        room = random.randint(101, 2999)

        return f"湖南省长沙市{county}{town}{village}{street_number}号{building}栋{unit}单元{room}室"

    def generate_phone(self):
        """生成电话号码"""
        prefixes = [
            "130",
            "131",
            "132",
            "133",
            "134",
            "135",
            "136",
            "137",
            "138",
            "139",
            "150",
            "151",
            "152",
            "153",
            "155",
            "156",
            "157",
            "158",
            "159",
            "180",
            "181",
            "182",
            "183",
            "184",
            "185",
            "186",
            "187",
            "188",
            "189",
        ]
        prefix = random.choice(prefixes)
        suffix = "".join([str(random.randint(0, 9)) for _ in range(8)])
        return f"{prefix}{suffix}"

    def generate_dates(self):
        """生成入伍和退伍日期"""
        # 入伍日期（1990-2020年之间）
        start_date = date(1990, 1, 1)
        end_date = date(2020, 12, 31)
        days_diff = (end_date - start_date).days
        enlistment_date = start_date + timedelta(days=random.randint(0, days_diff))

        # 退伍日期（入伍后2-20年）
        service_years = random.randint(2, 20)
        discharge_date = date(
            enlistment_date.year + service_years,
            random.choice([9, 12]),  # 9月或12月退伍
            random.choice([1, 15, 30]),
        )

        return enlistment_date, discharge_date

    def generate_work_unit(self):
        """生成工作单位"""
        unit_types = [
            "有限公司",
            "股份有限公司",
            "科技有限公司",
            "建设有限公司",
            "贸易有限公司",
        ]
        company_names = [
            "华为",
            "腾讯",
            "阿里巴巴",
            "百度",
            "京东",
            "美团",
            "滴滴",
            "字节跳动",
            "小米",
            "联想",
        ]

        if random.random() < 0.3:  # 30%的人没有工作单位
            return ""

        company = random.choice(company_names)
        unit_type = random.choice(unit_types)
        return f"长沙{company}{unit_type}"

    def generate_single_roster(self, serial_number=None):
        """生成单个退伍军人记录"""
        name = self.generate_name()
        county = random.choice(self.counties)
        town = random.choice(self.towns)
        village = random.choice(self.villages)

        enlistment_date, discharge_date = self.generate_dates()

        roster_data = {
            "serial_number": serial_number,
            "name": name,
            "alias": self.generate_alias(name),
            "ethnicity": random.choice(self.ethnicities),
            "id_number": self.generate_id_number(),
            "political_status": random.choice(self.political_statuses),
            "education_level": random.choice(self.education_levels),
            "gender": random.choice(["男", "女"]),
            "birth_date": date(
                random.randint(1960, 1995), random.randint(1, 12), random.randint(1, 28)
            ),
            "household_registration": self.generate_address(county, town, village),
            "home_address": self.generate_address(county, town, village),
            "contact_person": self.generate_name(),
            "contact_phone": self.generate_phone(),
            "work_unit": self.generate_work_unit(),
            "email": f"{name.lower()}@example.com" if random.random() < 0.5 else "",
            "emergency_contact": self.generate_name(),
            "emergency_phone": self.generate_phone(),
            "enlistment_date": enlistment_date,
            "enlistment_location": f"{county}人民武装部",
            "military_branch": random.choice(self.military_branches),
            "discharge_unit": f"某{random.choice(['师', '旅', '团', '营'])}",
            "professional_category": random.choice(self.professional_categories),
            "professional_name": random.choice(self.professional_names),
            "military_rank": random.choice(self.ranks),
            "discharge_date": discharge_date,
            "reserve_service_status": random.choice(self.reserve_statuses),
            "county": county,
            "town": town,
            "village": village,
            "fill_date": date.today(),
            "remarks": (
                f"<p>优秀退伍军人，服役期间表现良好，多次获得嘉奖。</p>"
                if random.random() < 0.3
                else ""
            ),
        }

        return roster_data

    def generate_batch_data(self, count=100):
        """批量生成退伍军人数据"""
        generated_count = 0
        for i in range(1, count + 1):
            try:
                roster_data = self.generate_single_roster(i)
                self.service.create_roster(roster_data)
                generated_count += 1
                print(
                    f"✅ 已生成第 {generated_count} 条退伍军人记录: {roster_data['name']}"
                )
            except Exception as e:
                print(f"❌ 生成第 {i} 条记录失败: {str(e)}")

        print(f"\n🎉 退伍军人数据生成完成！共生成 {generated_count} 条记录")
        return generated_count


# 创建全局实例
veteran_roster_generator = VeteranRosterDataGenerator()


if __name__ == "__main__":
    # 生成测试数据
    print("开始生成退伍军人花名册测试数据...")
    veteran_roster_generator.generate_batch_data(50)
