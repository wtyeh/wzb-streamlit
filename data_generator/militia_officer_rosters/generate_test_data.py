"""
民兵干部花名册测试数据生成器 - 生成100条测试数据
参考专武干部生成器，使用faker库生成随机数据，并为每个民兵干部生成随机头像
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
from app.services.militia_officer_roster_service import militia_officer_roster_service

# 初始化Faker，使用中文
fake = Faker("zh_CN")


def create_random_avatar(name: str, photo_dir: Path, roster_id: int) -> str:
    """
    创建随机头像
    为每个民兵干部生成独特的头像图片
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

        # 绘制军装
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
        filename = f"militia_officer_{roster_id:03d}_{name.replace(' ', '_')}.jpg"
        photo_path = photo_dir / filename
        image.save(photo_path, "JPEG", quality=90)

        return str(photo_path)

    except Exception as e:
        print(f"创建头像失败: {e}")
        return None


def generate_militia_officer_data(roster_id: int, upload_dir: Path) -> dict:
    """
    生成单个民兵干部的完整数据
    """
    # 民兵干部职别列表
    positions = [
        "民兵连长",
        "民兵副连长",
        "民兵排长",
        "民兵副排长",
        "民兵班长",
        "民兵副班长",
        "民兵小组长",
        "民兵战士",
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
        "市政府",
        "区政府",
        "街道办事处",
        "社区居委会",
        "教育局",
        "卫生局",
        "公安局",
        "消防局",
        "交通局",
        "建设局",
        "财政局",
        "人社局",
        "民政局",
        "农业局",
        "文旅局",
        "环保局",
        "水务局",
        "国税局",
        "地税局",
        "工商局",
        "质监局",
        "食药监局",
        "银行",
        "保险公司",
        "医院",
        "学校",
        "企业",
        "工厂",
        "商场",
        "酒店",
    ]

    # 工作职别列表
    work_positions = [
        "科长",
        "副科长",
        "科员",
        "主任科员",
        "副主任科员",
        "处长",
        "副处长",
        "主任",
        "副主任",
        "经理",
        "副经理",
        "主管",
        "主办",
        "职员",
        "技术员",
        "工程师",
        "高级工程师",
        "教师",
        "医生",
        "护士",
        "警察",
        "消防员",
        "司机",
        "会计",
        "出纳",
        "文员",
        "销售员",
        "服务员",
        "保安",
    ]

    # 所属单位列表
    units = [
        "朝阳区人武部",
        "海淀区人武部",
        "西城区人武部",
        "东城区人武部",
        "丰台区人武部",
        "石景山区人武部",
        "门头沟区人武部",
        "房山区人武部",
        "通州区人武部",
        "顺义区人武部",
        "昌平区人武部",
        "大兴区人武部",
        "怀柔区人武部",
        "平谷区人武部",
        "密云区人武部",
        "延庆区人武部",
    ]

    # 生成基本信息
    name = fake.name()
    position = random.choice(positions)
    gender = random.choice(["男", "女"])
    ethnicity = random.choice(ethnicities)
    political_status = random.choice(political_status_list)
    education_level = random.choice(education_levels)

    # 生成日期 - 确保合理的年龄
    birth_date = fake.date_of_birth(minimum_age=20, maximum_age=55)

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

    # 备注信息
    remarks = f"{name}同志积极参与民兵训练，表现优秀，具有良好的军事素质和政治觉悟。"

    # 年度和单位
    year = datetime.now().year
    unit_filter = random.choice(units)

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
        "remarks": remarks,
        "year": year,
        "unit_filter": unit_filter,
        "photo": photo_path,
    }


def generate_100_militia_officer_rosters():
    """
    生成100条民兵干部花名册测试数据
    """
    print("🚀 开始生成100条民兵干部花名册测试数据...")
    print("=" * 60)

    # 初始化数据库
    print("📊 初始化数据库...")
    init_database()

    # 创建照片保存目录
    upload_dir = project_root / "uploads" / "militia_officer_roster"
    upload_dir.mkdir(parents=True, exist_ok=True)
    print(f"📁 照片保存目录: {upload_dir}")

    # 生成数据统计
    success_count = 0
    failed_count = 0
    generated_rosters = []

    for i in range(1, 101):
        try:
            print(f"\n🔄 正在生成第 {i} 条数据...")

            # 生成民兵干部数据
            roster_data = generate_militia_officer_data(i, upload_dir)

            # 保存到数据库
            new_roster = militia_officer_roster_service.create_roster(roster_data)

            # 记录成功信息
            generated_rosters.append(
                {
                    "id": new_roster.id,
                    "name": new_roster.name,
                    "position": new_roster.position,
                    "unit_filter": new_roster.unit_filter,
                    "photo_path": roster_data.get("photo"),
                }
            )

            success_count += 1
            print(
                f"✅ 成功生成: {new_roster.name} ({new_roster.position}) - 单位: {new_roster.unit_filter} - ID: {new_roster.id}"
            )

            # 每10条显示一次进度
            if i % 10 == 0:
                print(f"📊 进度: {i}/100 (成功: {success_count}, 失败: {failed_count})")

        except Exception as e:
            print(f"❌ 第{i}条数据生成失败: {str(e)}")
            failed_count += 1
            continue

    # 生成完成报告
    report = {
        "generation_time": datetime.now().isoformat(),
        "total_requested": 100,
        "success_count": success_count,
        "failed_count": failed_count,
        "success_rate": f"{(success_count/100)*100:.1f}%",
        "photo_directory": str(upload_dir),
        "generated_rosters": generated_rosters,
    }

    # 保存报告
    report_path = project_root / "militia_officer_roster_generation_report.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    # 输出最终统计
    print("\n" + "=" * 60)
    print("🎯 数据生成完成!")
    print("=" * 60)
    print(f"📊 总计请求: 100 条")
    print(f"✅ 成功生成: {success_count} 条")
    print(f"❌ 生成失败: {failed_count} 条")
    print(f"📈 成功率: {(success_count/100)*100:.1f}%")
    print(f"📁 照片目录: {upload_dir}")
    print(f"📄 生成报告: {report_path}")
    print("=" * 60)

    if success_count >= 90:
        print("🎉 恭喜！数据生成非常成功！")
    elif success_count >= 70:
        print("👍 数据生成基本成功！")
    else:
        print("⚠️ 生成过程中遇到较多问题，请检查错误信息。")

    return success_count, failed_count


def generate_simple_test_data():
    """
    生成简单的5条测试数据（原有功能保留）
    """
    print("初始化数据库...")
    init_database()

    # 测试数据
    test_rosters = [
        {
            "name": "张军",
            "position": "民兵连长",
            "gender": "男",
            "birth_date": date(1985, 3, 15),
            "ethnicity": "汉族",
            "political_status": "党员",
            "education_level": "本科",
            "work_unit": "市政府",
            "work_position": "科员",
            "address": "北京市朝阳区建国路123号",
            "contact_phone": "13801234567",
            "id_number": "110101198503151234",
            "email": "zhangjun@example.com",
            "year": datetime.now().year,
            "unit_filter": "朝阳区人武部",
        },
        {
            "name": "李红",
            "position": "民兵副连长",
            "gender": "女",
            "birth_date": date(1988, 7, 20),
            "ethnicity": "汉族",
            "political_status": "团员",
            "education_level": "大专",
            "work_unit": "教育局",
            "work_position": "教师",
            "address": "北京市朝阳区望京街道456号",
            "contact_phone": "13902345678",
            "id_number": "110101198807201234",
            "email": "lihong@example.com",
            "year": datetime.now().year,
            "unit_filter": "朝阳区人武部",
        },
        {
            "name": "王强",
            "position": "民兵排长",
            "gender": "男",
            "birth_date": date(1990, 11, 8),
            "ethnicity": "回族",
            "political_status": "群众",
            "education_level": "高中",
            "work_unit": "建筑公司",
            "work_position": "工程师",
            "address": "北京市海淀区中关村大街789号",
            "contact_phone": "13703456789",
            "id_number": "110101199011081234",
            "email": "wangqiang@example.com",
            "year": datetime.now().year,
            "unit_filter": "海淀区人武部",
        },
        {
            "name": "刘丽",
            "position": "民兵班长",
            "gender": "女",
            "birth_date": date(1992, 5, 12),
            "ethnicity": "汉族",
            "political_status": "党员",
            "education_level": "中专",
            "work_unit": "医院",
            "work_position": "护士",
            "address": "北京市西城区西单北大街321号",
            "contact_phone": "13604567890",
            "id_number": "110101199205121234",
            "email": "liuli@example.com",
            "year": datetime.now().year,
            "unit_filter": "西城区人武部",
        },
        {
            "name": "陈伟",
            "position": "民兵副班长",
            "gender": "男",
            "birth_date": date(1987, 9, 25),
            "ethnicity": "满族",
            "political_status": "民主党派",
            "education_level": "研究生",
            "work_unit": "科研院所",
            "work_position": "研究员",
            "address": "北京市丰台区南四环东路654号",
            "contact_phone": "13505678901",
            "id_number": "110101198709251234",
            "email": "chenwei@example.com",
            "year": datetime.now().year,
            "unit_filter": "丰台区人武部",
        },
    ]

    created_count = 0
    for roster_data in test_rosters:
        try:
            roster = militia_officer_roster_service.create_roster(roster_data)
            created_count += 1
            print(f"✅ 创建成功: {roster.name} - {roster.position}")
        except Exception as e:
            print(f"❌ 创建失败: {roster_data['name']} - {str(e)}")

    print(f"\n🎉 总共创建了 {created_count} 条民兵干部花名册记录！")


if __name__ == "__main__":
    try:
        print("🏁 民兵干部花名册测试数据生成器")
        print("=" * 60)

        # 支持命令行参数
        choice = "1"  # 默认选择完整测试数据
        if len(sys.argv) > 1:
            choice = sys.argv[1]
        else:
            print("选择生成模式：")
            print("1. 生成100条带头像的完整测试数据 (推荐)")
            print("2. 生成5条简单测试数据 (快速测试)")
            print("=" * 60)

            try:
                choice = input("请输入选择 (1 或 2，默认为 1): ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\n使用默认选择: 生成100条完整测试数据")
                choice = "1"

        if choice == "2":
            print("\n🚀 开始生成简单测试数据...")
            generate_simple_test_data()
        else:
            print("\n🚀 开始生成100条完整测试数据...")
            print("📋 本程序将生成100条带有随机头像的民兵干部花名册测试数据")
            print("⏱️ 预计需要3-5分钟时间...")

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
            success_count, failed_count = generate_100_militia_officer_rosters()

            # 最终结果
            if success_count > 0:
                print(
                    f"\n🚀 任务完成！成功生成了 {success_count} 条民兵干部花名册测试数据！"
                )
                print("💡 现在您可以在民兵干部花名册页面中查看这些数据了。")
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
