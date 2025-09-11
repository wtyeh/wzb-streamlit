"""
应征入伍人员花名册测试数据生成器
"""

import random
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from app.models.enlistment_roster import EnlistmentRoster
from app.services.enlistment_roster_service import enlistment_roster_service


class EnlistmentRosterDataGenerator:
    """应征入伍人员花名册数据生成器"""

    def __init__(self):
        # 姓名样本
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

        self.male_names = [
            "伟",
            "强",
            "军",
            "磊",
            "涛",
            "勇",
            "超",
            "杰",
            "华",
            "鹏",
            "飞",
            "辉",
            "明",
            "刚",
            "峰",
            "亮",
            "斌",
            "龙",
            "浩",
            "宇",
        ]

        self.female_names = [
            "丽",
            "娜",
            "敏",
            "静",
            "秀",
            "美",
            "萍",
            "红",
            "艳",
            "玲",
            "芳",
            "莉",
            "燕",
            "霞",
            "花",
            "琴",
            "梅",
            "月",
            "凤",
            "洁",
        ]

        # 县区样本
        self.counties = [
            "武陵区",
            "鼎城区",
            "安乡县",
            "汉寿县",
            "澧县",
            "临澧县",
            "桃源县",
            "石门县",
        ]

        # 镇街道样本
        self.towns = {
            "武陵区": ["丹洲乡", "河洑镇", "芷兰街道", "永安街道", "府坪街道"],
            "鼎城区": ["蒿子港镇", "中河口镇", "韩公渡镇", "灌溪镇", "花岩溪镇"],
            "安乡县": ["深柳镇", "黄山头镇", "焦圻镇", "官垱镇", "大鲸港镇"],
            "汉寿县": ["沧港镇", "太子庙镇", "朱家铺镇", "罐头嘴镇", "毛家滩乡"],
            "澧县": ["澧阳街道", "小渡口镇", "梦溪镇", "复兴厂镇", "盐井镇"],
            "临澧县": ["安福镇", "佘市桥镇", "四新岗镇", "新安镇", "停弦渡镇"],
            "桃源县": ["漳江街道", "文昌街道", "陬市镇", "理公港镇", "热市镇"],
            "石门县": ["楚江街道", "蒙泉镇", "易家渡镇", "皂市镇", "维新镇"],
        }

        # 村社区样本
        self.villages = [
            "新建村",
            "前进村",
            "建设村",
            "和平村",
            "幸福村",
            "团结村",
            "胜利村",
            "东风村",
            "红星村",
            "光明村",
            "向阳村",
            "五星村",
            "新华村",
            "永红村",
            "红旗村",
            "立新村",
            "新民社区",
            "建设社区",
            "和谐社区",
            "阳光社区",
            "花园社区",
            "新城社区",
            "福利社区",
            "康乐社区",
        ]

        # 政治面貌样本
        self.political_statuses = ["中共党员", "中共预备党员", "共青团员", "群众"]

        # 文化程度样本
        self.education_levels = ["高中", "中专", "大专", "本科", "硕士"]

        # 民族样本
        self.ethnicities = ["汉族", "土家族", "苗族", "白族", "回族"]

        # 应征相关选项
        self.enlistment_intentions = ["非常愿意", "愿意", "一般", "不太愿意"]
        self.preferred_services = [
            "陆军",
            "海军",
            "空军",
            "火箭军",
            "战略支援部队",
            "武警部队",
        ]
        self.physical_conditions = ["优秀", "良好", "一般"]

        # 特长技能样本
        self.skills = [
            "计算机操作",
            "汽车驾驶",
            "电工技能",
            "焊接技术",
            "机械维修",
            "网络维护",
            "英语沟通",
            "文字写作",
            "体育特长",
            "音乐特长",
            "美术设计",
            "摄影技术",
            "厨师技能",
            "建筑施工",
            "医疗护理",
        ]

    def generate_name(self, gender: str) -> str:
        """生成姓名"""
        surname = random.choice(self.surnames)
        if gender == "男":
            given_name = random.choice(self.male_names)
            if random.random() < 0.3:  # 30%概率生成双字名
                given_name += random.choice(self.male_names)
        else:
            given_name = random.choice(self.female_names)
            if random.random() < 0.3:
                given_name += random.choice(self.female_names)
        return surname + given_name

    def generate_id_number(self, birth_date: date, gender: str) -> str:
        """生成身份证号"""
        # 地区码（湖南常德）
        area_code = "430700"

        # 出生日期
        birth_str = birth_date.strftime("%Y%m%d")

        # 顺序码（第17位奇数为男，偶数为女）
        sequence = random.randint(100, 999)
        if gender == "男" and sequence % 2 == 0:
            sequence += 1
        elif gender == "女" and sequence % 2 == 1:
            sequence += 1

        # 校验码（简化处理，随机生成）
        check_code = random.choice("0123456789X")

        return area_code + birth_str + str(sequence) + check_code

    def generate_phone(self) -> str:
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
        return prefix + suffix

    def generate_birth_date(self, min_age: int = 18, max_age: int = 25) -> date:
        """生成出生日期"""
        today = date.today()
        min_birth = today - timedelta(days=max_age * 365)
        max_birth = today - timedelta(days=min_age * 365)

        delta = max_birth - min_birth
        random_days = random.randint(0, delta.days)
        return min_birth + timedelta(days=random_days)

    def generate_address(self, county: str, town: str, village: str) -> str:
        """生成家庭地址"""
        street_number = random.randint(1, 999)
        return f"{county}{town}{village}{street_number}号"

    def generate_party_join_date(self, birth_date: date, political_status: str) -> date:
        """生成入党时间"""
        if political_status not in ["中共党员", "中共预备党员"]:
            return None

        # 入党一般在18岁以后
        min_join_age = 18
        max_join_age = 25

        min_join_date = date(
            birth_date.year + min_join_age, birth_date.month, birth_date.day
        )
        max_join_date = date(
            birth_date.year + max_join_age, birth_date.month, birth_date.day
        )

        # 不能超过今天
        today = date.today()
        if min_join_date > today:
            return None
        if max_join_date > today:
            max_join_date = today

        delta = max_join_date - min_join_date
        if delta.days <= 0:
            return min_join_date

        random_days = random.randint(0, delta.days)
        return min_join_date + timedelta(days=random_days)

    def generate_test_data(self, count: int = 20) -> list:
        """生成测试数据"""
        test_data = []

        for i in range(count):
            # 基本信息
            gender = random.choice(["男", "女"])
            name = self.generate_name(gender)
            birth_date = self.generate_birth_date()
            id_number = self.generate_id_number(birth_date, gender)

            # 地区信息
            county = random.choice(self.counties)
            town = random.choice(self.towns[county])
            village = random.choice(self.villages)

            # 政治面貌和入党时间
            political_status = random.choice(self.political_statuses)
            party_join_date = self.generate_party_join_date(
                birth_date, political_status
            )

            # 联系信息
            home_phone = self.generate_phone()
            contact_phone = self.generate_phone()
            home_address = self.generate_address(county, town, village)

            # 应征信息
            enlistment_intention = random.choice(self.enlistment_intentions)
            preferred_service = random.choice(self.preferred_services)
            physical_condition = random.choice(self.physical_conditions)

            # 特长技能
            num_skills = random.randint(1, 3)
            selected_skills = random.sample(self.skills, num_skills)
            special_skills = "、".join(selected_skills)

            # 工作信息（部分人有工作）
            work_unit = ""
            work_position = ""
            if random.random() < 0.7:  # 70%的人有工作
                companies = ["某某公司", "某某厂", "某某店", "某某合作社", "某某农场"]
                positions = ["员工", "技术员", "销售员", "客服", "操作工"]
                work_unit = f"{random.choice(companies)}"
                work_position = random.choice(positions)

            # 备注信息
            remarks_templates = [
                "积极要求进步，思想品德良好。",
                "体能素质优秀，有较强的组织能力。",
                "学习成绩优良，专业技能扎实。",
                "性格开朗，善于沟通交流。",
                "工作认真负责，有团队协作精神。",
                "身体健康，无不良嗜好。",
            ]
            remarks = f"<p>{random.choice(remarks_templates)}</p>"

            roster_data = {
                "serial_number": i + 1,
                "name": name,
                "gender": gender,
                "ethnicity": random.choice(self.ethnicities),
                "id_number": id_number,
                "political_status": political_status,
                "education_level": random.choice(self.education_levels),
                "birth_date": birth_date,
                "party_join_date": party_join_date,
                "home_address": home_address,
                "home_phone": home_phone,
                "contact_phone": contact_phone,
                "email": f"{name.lower()}@example.com" if random.random() < 0.5 else "",
                "work_unit": work_unit,
                "work_position": work_position,
                "emergency_contact": (
                    f"{name[0]}父" if random.random() < 0.6 else f"{name[0]}母"
                ),
                "emergency_phone": self.generate_phone(),
                "enlistment_intention": enlistment_intention,
                "preferred_service": preferred_service,
                "physical_condition": physical_condition,
                "special_skills": special_skills,
                "county": county,
                "town": town,
                "village": village,
                "fill_date": date.today() - timedelta(days=random.randint(0, 90)),
                "register_year": 2024,
                "remarks": remarks,
            }

            test_data.append(roster_data)

        return test_data

    def create_test_data(self, count: int = 20):
        """创建测试数据到数据库"""
        test_data = self.generate_test_data(count)

        for data in test_data:
            try:
                enlistment_roster_service.create_roster(data)
                print(f"✓ 创建应征入伍人员: {data['name']}")
            except Exception as e:
                print(f"✗ 创建失败 {data['name']}: {str(e)}")

        print(f"\n完成！共生成 {count} 条应征入伍人员测试数据")


# 创建全局实例
enlistment_roster_data_generator = EnlistmentRosterDataGenerator()


if __name__ == "__main__":
    # 生成90条测试数据
    generator = EnlistmentRosterDataGenerator()
    generator.create_test_data(90)
