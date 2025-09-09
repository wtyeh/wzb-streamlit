"""
普通民兵花名册测试数据生成器 - 生成120条测试数据
严格参考民兵干部花名册生成器，使用faker库生成随机数据，并为每个普通民兵生成随机头像
"""

import json
import os
import random
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

from faker import Faker
from PIL import Image, ImageDraw, ImageFont

# 添加项目根目录到Python路径
try:
    project_root = Path(__file__).parent.parent.parent
except NameError:
    # 如果__file__不存在，使用当前工作目录
    project_root = Path.cwd()

sys.path.insert(0, str(project_root))

from app.database import init_database
from app.services.ordinary_militia_roster_service import ordinary_militia_roster_service

# 初始化Faker，使用中文
fake = Faker("zh_CN")


def create_random_avatar(name: str, photo_dir: Path, roster_id: int) -> str:
    """
    创建随机头像
    为每个普通民兵生成独特的头像图片
    """
    try:
        # 确保目录存在
        photo_dir.mkdir(parents=True, exist_ok=True)

        # 图片尺寸
        width, height = 300, 400

        # 随机背景颜色 - 使用军绿色调
        background_colors = [
            (75, 83, 32),  # 军绿色
            (89, 89, 89),  # 军灰色
            (107, 142, 35),  # 橄榄绿
            (85, 107, 47),  # 暗橄榄绿
            (105, 105, 105),  # 暗灰色
            (72, 61, 139),  # 暗石板蓝
            (47, 79, 79),  # 暗石板灰
            (60, 60, 60),  # 炭黑色
        ]

        # 皮肤颜色变化
        skin_colors = [
            (255, 220, 177),  # 标准肤色
            (241, 194, 125),  # 偏黄肤色
            (224, 172, 105),  # 偏棕肤色
            (255, 219, 172),  # 白皙肤色
            (238, 203, 173),  # 自然肤色
        ]

        bg_color = random.choice(background_colors)
        skin_color = random.choice(skin_colors)

        # 创建图像
        image = Image.new("RGB", (width, height), bg_color)
        draw = ImageDraw.Draw(image)

        # 绘制头部轮廓
        head_margin = 60
        head_top = 50
        head_bottom = height - 80
        head_bbox = [head_margin, head_top, width - head_margin, head_bottom]

        # 绘制脸部
        draw.ellipse(head_bbox, fill=skin_color, outline=(139, 69, 19), width=2)

        # 计算面部特征位置
        face_center_x = width // 2
        face_width = width - 2 * head_margin

        # 绘制眼睛
        eye_y = head_top + face_width // 4
        eye_size = 8
        left_eye_x = face_center_x - face_width // 6
        right_eye_x = face_center_x + face_width // 6

        # 左眼
        draw.ellipse(
            [
                left_eye_x - eye_size,
                eye_y - eye_size // 2,
                left_eye_x + eye_size,
                eye_y + eye_size // 2,
            ],
            fill=(0, 0, 0),
        )

        # 右眼
        draw.ellipse(
            [
                right_eye_x - eye_size,
                eye_y - eye_size // 2,
                right_eye_x + eye_size,
                eye_y + eye_size // 2,
            ],
            fill=(0, 0, 0),
        )

        # 绘制眉毛
        eyebrow_y = eye_y - 15
        draw.line(
            [left_eye_x - 10, eyebrow_y, left_eye_x + 10, eyebrow_y],
            fill=(101, 67, 33),
            width=3,
        )

        draw.line(
            [right_eye_x - 10, eyebrow_y, right_eye_x + 10, eyebrow_y],
            fill=(101, 67, 33),
            width=3,
        )

        # 绘制鼻子
        nose_y = eye_y + 30
        nose_size = 4
        draw.ellipse(
            [
                face_center_x - nose_size,
                nose_y - nose_size // 2,
                face_center_x + nose_size,
                nose_y + nose_size // 2,
            ],
            fill=(200, 180, 140),
        )

        # 绘制嘴巴
        mouth_y = nose_y + 25
        mouth_width = 20
        draw.arc(
            [
                face_center_x - mouth_width,
                mouth_y,
                face_center_x + mouth_width,
                mouth_y + 15,
            ],
            0,
            180,
            fill=(139, 69, 19),
            width=3,
        )

        # 绘制头发
        hair_color = random.choice(
            [(0, 0, 0), (54, 54, 54), (101, 67, 33), (139, 69, 19)]
        )
        hair_bbox = [
            head_margin - 10,
            head_top - 20,
            width - head_margin + 10,
            head_top + face_width // 3,
        ]
        draw.ellipse(hair_bbox, fill=hair_color)

        # 绘制民兵制服
        uniform_colors = [
            (75, 83, 32),  # 军绿色
            (89, 89, 89),  # 军灰色
            (107, 142, 35),  # 橄榄绿
            (85, 107, 47),  # 暗橄榄绿
        ]
        uniform_color = random.choice(uniform_colors)

        uniform_top = head_bottom - 30
        uniform_bbox = [head_margin - 20, uniform_top, width - head_margin + 20, height]
        draw.rectangle(uniform_bbox, fill=uniform_color)

        # 添加领子
        collar_color = tuple(max(0, c - 30) for c in uniform_color)
        draw.polygon(
            [
                (face_center_x - 30, uniform_top),
                (face_center_x, uniform_top + 20),
                (face_center_x + 30, uniform_top),
                (face_center_x + 40, uniform_top + 30),
                (face_center_x - 40, uniform_top + 30),
            ],
            fill=collar_color,
        )

        # 添加姓名标签
        try:
            # 尝试使用中文字体
            font_paths = [
                "C:/Windows/Fonts/simhei.ttf",  # 黑体
                "C:/Windows/Fonts/simsun.ttc",  # 宋体
                "C:/Windows/Fonts/msyh.ttc",  # 微软雅黑
                "C:/Windows/Fonts/arial.ttf",  # Arial
            ]

            font = None
            for font_path in font_paths:
                if os.path.exists(font_path):
                    font = ImageFont.truetype(font_path, 24)
                    break

            if font is None:
                font = ImageFont.load_default()

        except Exception:
            font = ImageFont.load_default()

        # 在图片底部绘制姓名
        text_bbox = draw.textbbox((0, 0), name, font=font)
        text_width = text_bbox[2] - text_bbox[0]
        text_height = text_bbox[3] - text_bbox[1]

        text_x = (width - text_width) // 2
        text_y = height - 40

        # 绘制文字背景
        padding = 10
        draw.rectangle(
            [
                text_x - padding,
                text_y - padding,
                text_x + text_width + padding,
                text_y + text_height + padding,
            ],
            fill=(255, 255, 255, 220),
            outline=(0, 0, 0),
        )

        # 绘制文字
        draw.text((text_x, text_y), name, fill=(0, 0, 0), font=font)

        # 保存图片
        filename = f"ordinary_militia_{roster_id:03d}_{name.replace(' ', '_')}.jpg"
        photo_path = photo_dir / filename
        image.save(photo_path, "JPEG", quality=90)

        return str(photo_path)

    except Exception as e:
        print(f"创建头像失败: {e}")
        return None


def generate_ordinary_militia_data(roster_id: int, upload_dir: Path) -> dict:
    """
    生成单个普通民兵的完整数据
    """
    # 普通民兵职务列表
    positions = [
        "民兵",
        "班长",
        "副班长",
        "小组长",
        "联络员",
        "通信员",
        "救护员",
        "战士",
        "预备队员",
        "应急队员",
    ]

    # 民族列表
    ethnicities = [
        "汉族",
        "蒙古族",
        "回族",
        "藏族",
        "维吾尔族",
        "苗族",
        "彝族",
        "壮族",
        "布依族",
        "朝鲜族",
        "满族",
        "侗族",
        "瑶族",
        "白族",
        "土家族",
        "哈尼族",
        "哈萨克族",
        "傣族",
    ]

    # 政治面貌列表
    political_status_list = [
        "中共党员",
        "中共预备党员",
        "共青团员",
        "民革党员",
        "民盟盟员",
        "民建会员",
        "民进会员",
        "农工党党员",
        "致公党党员",
        "九三学社社员",
        "台盟盟员",
        "群众",
    ]

    # 文化程度列表
    education_levels = ["小学", "初中", "高中", "中专", "大专", "本科", "硕士", "博士"]

    # 工作单位列表
    work_units = [
        "农业合作社",
        "村委会",
        "社区服务中心",
        "乡镇企业",
        "个体工商户",
        "家庭农场",
        "专业合作社",
        "物业公司",
        "超市",
        "餐饮店",
        "修理厂",
        "建筑公司",
        "运输公司",
        "加工厂",
        "养殖场",
        "种植基地",
        "电商企业",
        "快递公司",
        "保安公司",
        "清洁公司",
        "教育培训机构",
        "诊所",
        "药店",
        "银行营业点",
        "保险代理",
        "房产中介",
        "装修公司",
        "汽车销售",
        "家电维修",
        "服装店",
    ]

    # 工作职务列表
    work_positions = [
        "负责人",
        "经理",
        "主管",
        "组长",
        "队长",
        "技术员",
        "操作员",
        "销售员",
        "服务员",
        "收银员",
        "司机",
        "保安",
        "清洁工",
        "维修工",
        "农民",
        "个体户",
        "自由职业者",
        "临时工",
        "兼职人员",
        "志愿者",
        "文员",
        "会计",
        "出纳",
        "库管",
        "质检员",
        "包装工",
        "装卸工",
        "配送员",
        "客服",
        "导购",
    ]

    # 县区列表
    counties = [
        "朝阳区",
        "海淀区",
        "西城区",
        "东城区",
        "丰台区",
        "石景山区",
        "门头沟区",
        "房山区",
        "通州区",
        "顺义区",
        "昌平区",
        "大兴区",
        "怀柔区",
        "平谷区",
        "密云区",
        "延庆区",
    ]

    # 镇街道列表
    towns = [
        "建国门街道",
        "朝阳门街道",
        "东华门街道",
        "景山街道",
        "交道口街道",
        "安定门街道",
        "北新桥街道",
        "东四街道",
        "东直门街道",
        "和平里街道",
        "前门街道",
        "崇文门外街道",
        "东花市街道",
        "龙潭街道",
        "体育馆路街道",
        "天坛街道",
        "永定门外街道",
        "左安门街道",
        "大栅栏街道",
        "天桥街道",
        "椿树街道",
        "陶然亭街道",
        "广安门内街道",
        "牛街街道",
        "白纸坊街道",
        "广安门外街道",
        "马连道街道",
        "月坛街道",
        "复兴门外街道",
        "德胜门外街道",
    ]

    # 村社区列表
    villages = [
        "第一社区",
        "第二社区",
        "第三社区",
        "东里社区",
        "西里社区",
        "南里社区",
        "北里社区",
        "中心社区",
        "新村社区",
        "老村社区",
        "花园社区",
        "阳光社区",
        "绿苑社区",
        "和谐社区",
        "幸福社区",
        "安居社区",
        "康乐社区",
        "文明社区",
        "团结社区",
        "进步社区",
        "富强社区",
        "民主社区",
        "自由社区",
        "平等社区",
        "公正社区",
        "法治社区",
        "爱国社区",
        "敬业社区",
        "诚信社区",
        "友善社区",
    ]

    # 退役军人部队列表
    military_branches = [
        "中国人民解放军陆军",
        "中国人民解放军海军",
        "中国人民解放军空军",
        "中国人民解放军火箭军",
        "中国人民解放军战略支援部队",
        "中国人民武装警察部队",
        "北京军区",
        "沈阳军区",
        "济南军区",
        "南京军区",
        "广州军区",
        "成都军区",
        "兰州军区",
        "新疆军区",
        "西藏军区",
        "内蒙古军区",
    ]

    # 退役军衔列表
    military_ranks = [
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
        "上校",
    ]

    # 两委职务列表
    committee_positions = [
        "村委会主任",
        "村委会副主任",
        "村委会委员",
        "村委会会计",
        "村委会出纳",
        "党支部书记",
        "党支部副书记",
        "党支部委员",
        "党支部组织委员",
        "党支部宣传委员",
        "党支部纪检委员",
        "村民小组长",
        "妇联主任",
        "团支部书记",
        "监委会主任",
    ]

    # 生成基本信息
    name = fake.name()
    position = random.choice(positions)
    gender = random.choice(["男", "女"])
    ethnicity = random.choice(ethnicities)
    political_status = random.choice(political_status_list)
    education_level = random.choice(education_levels)

    # 生成日期 - 确保合理的年龄
    birth_date = fake.date_of_birth(minimum_age=18, maximum_age=60)

    # 工作信息
    work_unit = random.choice(work_units)
    work_position = random.choice(work_positions)

    # 联系信息
    address = fake.address()
    contact_phone = fake.phone_number()

    # 附加信息
    id_number = fake.ssn()  # 生成身份证号
    email = fake.email()
    emergency_contact = fake.name()
    emergency_phone = fake.phone_number()

    # 地理信息
    county = random.choice(counties)
    town = random.choice(towns)
    village = random.choice(villages)

    # 退役军人信息（30%概率）
    is_veteran = random.choice([True] + [False] * 2)  # 30%概率
    if is_veteran:
        military_branch = random.choice(military_branches)
        discharge_date = fake.date_between(start_date="-20y", end_date="-1y")
        military_rank = random.choice(military_ranks)
    else:
        military_branch = None
        discharge_date = None
        military_rank = None

    # 两委成员信息（20%概率）
    is_committee_member = random.choice([True] + [False] * 4)  # 20%概率
    if is_committee_member:
        committee_position = random.choice(committee_positions)
        committee_term_start = fake.date_between(start_date="-5y", end_date="today")
        committee_term_end = fake.date_between(start_date="today", end_date="+3y")
    else:
        committee_position = None
        committee_term_start = None
        committee_term_end = None

    # 填报时间（最近一年内）
    fill_date = fake.date_between(start_date="-1y", end_date="today")

    # 备注信息
    remarks = f"{name}同志积极参与民兵训练和社区服务，表现良好，具有较强的责任心和集体荣誉感。"

    # 生成照片
    photo_path = create_random_avatar(name, upload_dir, roster_id)

    # 返回完整数据
    return {
        "name": name,
        "position": position,
        "gender": gender,
        "birth_date": birth_date,
        "ethnicity": ethnicity,
        "political_status": political_status,
        "education_level": education_level,
        "work_unit": work_unit,
        "work_position": work_position,
        "address": address,
        "contact_phone": contact_phone,
        "id_number": id_number,
        "email": email,
        "emergency_contact": emergency_contact,
        "emergency_phone": emergency_phone,
        "county": county,
        "town": town,
        "village": village,
        "fill_date": fill_date,
        "is_veteran": is_veteran,
        "military_branch": military_branch,
        "discharge_date": discharge_date,
        "military_rank": military_rank,
        "is_committee_member": is_committee_member,
        "committee_position": committee_position,
        "committee_term_start": committee_term_start,
        "committee_term_end": committee_term_end,
        "remarks": remarks,
        "photo": photo_path,
    }


def generate_120_ordinary_militia_rosters():
    """
    生成120条普通民兵花名册测试数据
    """
    print("🚀 开始生成120条普通民兵花名册测试数据...")
    print("=" * 60)

    # 初始化数据库
    print("📊 初始化数据库...")
    init_database()

    # 创建照片保存目录
    upload_dir = project_root / "uploads" / "ordinary_militia_roster"
    upload_dir.mkdir(parents=True, exist_ok=True)
    print(f"📁 照片保存目录: {upload_dir}")

    # 生成数据统计
    success_count = 0
    failed_count = 0
    generated_rosters = []

    for i in range(1, 121):
        try:
            print(f"\n🔄 正在生成第 {i} 条数据...")

            # 生成普通民兵数据
            roster_data = generate_ordinary_militia_data(i, upload_dir)

            # 保存到数据库
            new_roster = ordinary_militia_roster_service.create_roster(roster_data)

            # 记录成功信息
            generated_rosters.append(
                {
                    "id": new_roster.id,
                    "name": new_roster.name,
                    "position": new_roster.position,
                    "county": new_roster.county,
                    "town": new_roster.town,
                    "village": new_roster.village,
                    "photo_path": roster_data.get("photo"),
                }
            )

            success_count += 1
            print(
                f"✅ 成功生成: {new_roster.name} ({new_roster.position}) - {new_roster.county} {new_roster.town} {new_roster.village} - ID: {new_roster.id}"
            )

            # 每10条显示一次进度
            if i % 10 == 0:
                print(f"📊 进度: {i}/120 (成功: {success_count}, 失败: {failed_count})")

        except Exception as e:
            print(f"❌ 第{i}条数据生成失败: {str(e)}")
            failed_count += 1
            continue

    # 生成完成报告
    report = {
        "generation_time": datetime.now().isoformat(),
        "total_requested": 120,
        "success_count": success_count,
        "failed_count": failed_count,
        "success_rate": f"{(success_count/120)*100:.1f}%",
        "photo_directory": str(upload_dir),
        "generated_rosters": generated_rosters,
    }

    # 保存报告
    report_path = project_root / "ordinary_militia_roster_generation_report.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    # 输出最终统计
    print("\n" + "=" * 60)
    print("🎯 数据生成完成!")
    print("=" * 60)
    print(f"📊 总计请求: 120 条")
    print(f"✅ 成功生成: {success_count} 条")
    print(f"❌ 生成失败: {failed_count} 条")
    print(f"📈 成功率: {(success_count/120)*100:.1f}%")
    print(f"📁 照片目录: {upload_dir}")
    print(f"📄 生成报告: {report_path}")
    print("=" * 60)

    if success_count >= 108:  # 90% of 120
        print("🎉 恭喜！数据生成非常成功！")
    elif success_count >= 84:  # 70% of 120
        print("👍 数据生成基本成功！")
    else:
        print("⚠️ 生成过程中遇到较多问题，请检查错误信息。")

    return success_count, failed_count


def generate_simple_test_data():
    """
    生成简单的5条测试数据（快速测试）
    """
    print("初始化数据库...")
    init_database()

    # 测试数据
    test_rosters = [
        {
            "name": "张民",
            "position": "民兵",
            "gender": "男",
            "birth_date": date(1990, 3, 15),
            "ethnicity": "汉族",
            "political_status": "群众",
            "education_level": "高中",
            "work_unit": "农业合作社",
            "work_position": "农民",
            "address": "北京市朝阳区某村123号",
            "contact_phone": "13801234567",
            "id_number": "110101199003151234",
            "email": "zhangmin@example.com",
            "county": "朝阳区",
            "town": "建国门街道",
            "village": "第一社区",
            "fill_date": date(2025, 1, 15),
            "is_veteran": False,
            "is_committee_member": False,
        },
        {
            "name": "李花",
            "position": "联络员",
            "gender": "女",
            "birth_date": date(1985, 7, 20),
            "ethnicity": "汉族",
            "political_status": "共青团员",
            "education_level": "大专",
            "work_unit": "村委会",
            "work_position": "文员",
            "address": "北京市海淀区某社区456号",
            "contact_phone": "13902345678",
            "id_number": "110101198507201234",
            "email": "lihua@example.com",
            "county": "海淀区",
            "town": "朝阳门街道",
            "village": "东里社区",
            "fill_date": date(2025, 2, 10),
            "is_veteran": False,
            "is_committee_member": True,
            "committee_position": "妇联主任",
            "committee_term_start": date(2024, 1, 1),
            "committee_term_end": date(2027, 1, 1),
        },
        {
            "name": "王强军",
            "position": "班长",
            "gender": "男",
            "birth_date": date(1988, 11, 8),
            "ethnicity": "回族",
            "political_status": "中共党员",
            "education_level": "本科",
            "work_unit": "建筑公司",
            "work_position": "技术员",
            "address": "北京市西城区某小区789号",
            "contact_phone": "13703456789",
            "id_number": "110101198811081234",
            "email": "wangqiangjun@example.com",
            "county": "西城区",
            "town": "东华门街道",
            "village": "西里社区",
            "fill_date": date(2025, 3, 5),
            "is_veteran": True,
            "military_branch": "中国人民解放军陆军",
            "discharge_date": date(2020, 9, 1),
            "military_rank": "上士",
            "is_committee_member": False,
        },
        {
            "name": "刘小红",
            "position": "救护员",
            "gender": "女",
            "birth_date": date(1992, 5, 12),
            "ethnicity": "汉族",
            "political_status": "中共预备党员",
            "education_level": "中专",
            "work_unit": "诊所",
            "work_position": "护士",
            "address": "北京市东城区某路321号",
            "contact_phone": "13604567890",
            "id_number": "110101199205121234",
            "email": "liuxiaohong@example.com",
            "county": "东城区",
            "town": "景山街道",
            "village": "南里社区",
            "fill_date": date(2025, 4, 1),
            "is_veteran": False,
            "is_committee_member": True,
            "committee_position": "村委会委员",
            "committee_term_start": date(2023, 6, 1),
            "committee_term_end": date(2026, 6, 1),
        },
        {
            "name": "陈大伟",
            "position": "应急队员",
            "gender": "男",
            "birth_date": date(1987, 9, 25),
            "ethnicity": "满族",
            "political_status": "群众",
            "education_level": "初中",
            "work_unit": "运输公司",
            "work_position": "司机",
            "address": "北京市丰台区某街654号",
            "contact_phone": "13505678901",
            "id_number": "110101198709251234",
            "email": "chendawei@example.com",
            "county": "丰台区",
            "town": "交道口街道",
            "village": "北里社区",
            "fill_date": date(2025, 5, 20),
            "is_veteran": True,
            "military_branch": "中国人民武装警察部队",
            "discharge_date": date(2018, 12, 1),
            "military_rank": "下士",
            "is_committee_member": False,
        },
    ]

    created_count = 0
    for roster_data in test_rosters:
        try:
            roster = ordinary_militia_roster_service.create_roster(roster_data)
            created_count += 1
            print(
                f"✅ 创建成功: {roster.name} - {roster.position} - {roster.county} {roster.town} {roster.village}"
            )
        except Exception as e:
            print(f"❌ 创建失败: {roster_data['name']} - {str(e)}")

    print(f"\n🎉 总共创建了 {created_count} 条普通民兵花名册记录！")


if __name__ == "__main__":
    try:
        print("🏁 普通民兵花名册测试数据生成器")
        print("=" * 60)

        # 支持命令行参数
        choice = "1"  # 默认选择完整测试数据
        if len(sys.argv) > 1:
            choice = sys.argv[1]
        else:
            print("选择生成模式：")
            print("1. 生成120条带头像的完整测试数据 (推荐)")
            print("2. 生成5条简单测试数据 (快速测试)")
            print("=" * 60)

            try:
                choice = input("请输入选择 (1 或 2，默认为 1): ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\n使用默认选择: 生成120条完整测试数据")
                choice = "1"

        if choice == "2":
            print("\n🚀 开始生成简单测试数据...")
            generate_simple_test_data()
        else:
            print("\n🚀 开始生成120条完整测试数据...")
            print("📋 本程序将生成120条带有随机头像的普通民兵花名册测试数据")
            print("⏱️ 预计需要4-6分钟时间...")

            # 检查依赖
            print("\n🔍 检查依赖包...")
            try:
                from faker import Faker
                from PIL import Image, ImageDraw, ImageFont

                print("✅ 所有依赖包已正确安装")
            except ImportError as e:
                print(f"❌ 缺少依赖包: {e}")
                print("请运行: pip install Pillow faker")
                sys.exit(1)

            # 执行生成
            success_count, failed_count = generate_120_ordinary_militia_rosters()

            # 最终结果
            if success_count > 0:
                print(
                    f"\n🚀 任务完成！成功生成了 {success_count} 条普通民兵花名册测试数据！"
                )
                print("💡 现在您可以在普通民兵花名册页面中查看这些数据了。")
            else:
                print("\n😞 很遗憾，没有成功生成任何数据。")
                print("💡 请检查上述错误信息并修复问题后重试。")

    except KeyboardInterrupt:
        print("\n⚠️ 用户手动中断了生成过程")
        print("💡 已生成的数据仍然保存在数据库中")
    except Exception as e:
        print(f"\n💥 程序运行时发生严重错误: {str(e)}")
        import traceback

        traceback.print_exc()
        print("💡 请将错误信息反馈给开发人员")
