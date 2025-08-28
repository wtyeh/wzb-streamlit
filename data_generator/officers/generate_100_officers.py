"""
生成100条专武干部测试数据
使用faker库生成随机数据，并为每个干部生成随机头像
"""

import json
import os
import random
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

from faker import Faker
from PIL import Image, ImageDraw, ImageFont

# 添加项目根目录到路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 导入项目模块
from app.services.officer_service import officer_service

# 初始化Faker，使用中文
fake = Faker("zh_CN")


def create_random_avatar(name: str, photo_dir: Path, officer_id: int) -> str:
    """
    创建随机头像
    为每个干部生成独特的头像图片
    """
    try:
        # 确保目录存在
        photo_dir.mkdir(parents=True, exist_ok=True)

        # 图片尺寸
        width, height = 300, 400

        # 随机背景颜色
        background_colors = [
            (45, 62, 80),  # 深蓝色
            (52, 73, 94),  # 蓝灰色
            (44, 62, 80),  # 深青色
            (46, 64, 83),  # 石板蓝
            (71, 85, 105),  # 石板灰
            (55, 65, 81),  # 灰蓝色
            (75, 85, 99),  # 冷灰色
            (107, 114, 128),  # 中性灰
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

        # 绘制衣服
        shirt_colors = [
            (0, 100, 0),  # 军绿色
            (25, 25, 112),  # 深蓝色
            (139, 69, 19),  # 棕色
            (105, 105, 105),  # 灰色
        ]
        shirt_color = random.choice(shirt_colors)

        shirt_top = head_bottom - 30
        shirt_bbox = [head_margin - 20, shirt_top, width - head_margin + 20, height]
        draw.rectangle(shirt_bbox, fill=shirt_color)

        # 添加领子
        collar_color = tuple(max(0, c - 30) for c in shirt_color)
        draw.polygon(
            [
                (face_center_x - 30, shirt_top),
                (face_center_x, shirt_top + 20),
                (face_center_x + 30, shirt_top),
                (face_center_x + 40, shirt_top + 30),
                (face_center_x - 40, shirt_top + 30),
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
        filename = f"officer_{officer_id:03d}_{name.replace(' ', '_')}.jpg"
        photo_path = photo_dir / filename
        image.save(photo_path, "JPEG", quality=90)

        return str(photo_path)

    except Exception as e:
        print(f"创建头像失败: {e}")
        return None


def generate_officer_data(officer_id: int, upload_dir: Path) -> dict:
    """
    生成单个干部的完整数据
    """
    # 职务列表
    positions = ["武装部教导员", "武装部部长", "武装部干事"]

    # 生成基本信息
    name = fake.name()
    position = random.choice(positions)

    # 生成日期 - 确保合理的年龄和工作时间
    birth_date = fake.date_of_birth(minimum_age=28, maximum_age=58)

    # 任职时间应该在出生后的合理年龄
    min_start_age = 22  # 最小工作年龄
    max_work_years = min(15, 2024 - birth_date.year - min_start_age)  # 最多工作15年

    if max_work_years > 0:
        work_years = random.randint(1, max_work_years)
        start_date = date(
            2024 - work_years, random.randint(1, 12), random.randint(1, 28)
        )
    else:
        start_date = fake.date_between(start_date="-5y", end_date="today")

    # 生成联系方式
    contact = fake.phone_number()

    # 生成详细的服役经历
    service_experiences = [
        f"{name}同志于{start_date.year}年{start_date.month}月开始担任{position}，在工作中表现突出，责任心强。",
        f"具有{2024 - start_date.year}年丰富的军事工作经验，熟悉部队管理和训练工作，多次获得上级表彰。",
        f"曾参与{random.randint(5, 20)}次重要军事训练任务，在实战演练中表现优秀，积累了丰富的实战经验。",
        f"在担任{position}期间，积极组织开展各类军事活动，提升了部队整体战斗力，得到领导和同志们的一致好评。",
        f"长期从事军事训练工作，对现代军事理论和战术有深入研究，多次在军事竞赛中取得优异成绩。",
    ]

    # 生成培训记录
    training_records = [
        f"参加过军事指挥培训、战术训练、政治教育等{random.randint(8, 25)}项专业培训课程，不断提升专业能力。",
        f"完成了{random.randint(2023, 2024)}年度基层军官能力提升培训，获得优秀学员称号。",
        f"定期参与上级组织的军事理论学习和实践训练，包括信息化作战、应急处置等现代军事技能培训。",
        f"积极参加各类专业技能培训和军事研讨活动，先后获得{random.randint(3, 8)}个专业技能证书。",
        f"多次参加跨区域联合训练和军事交流活动，在学习中不断完善自身军事素养。",
    ]

    # 生成资格认证
    cert_levels = ["初级", "中级", "高级"]
    cert_types = ["军事训练指导", "应急指挥", "信息化作战", "政治工作", "后勤保障"]

    qualifications = [
        f"具备{random.choice(cert_levels)}{random.choice(cert_types)}资格证书，证书编号：{random.randint(2020, 2024)}{random.randint(1000, 9999)}。",
        f"持有军事{random.choice(['指挥', '训练', '管理'])}专业资格认证，在相关领域具有扎实的理论基础和实践经验。",
        f"获得{random.choice(['优秀军事干部', '训练标兵', '先进工作者'])}荣誉称号，具备完善的军事职业素养。",
        f"通过{random.randint(2022, 2024)}年度军事专业技能考核，成绩优秀，具有相应的军事训练和管理资质。",
        f"拥有{random.choice(cert_types)}等级资格证书和相关专业技能认证，能够胜任各项军事工作。",
    ]

    # 生成照片
    photo_path = create_random_avatar(name, upload_dir, officer_id)

    # 返回完整数据
    return {
        "name": name,
        "position": position,
        "birth_date": birth_date,
        "contact": contact,
        "start_date": start_date,
        "service_experience": random.choice(service_experiences),
        "training": random.choice(training_records),
        "qualification": random.choice(qualifications),
        "photo": photo_path,
    }


def generate_100_officers():
    """
    生成100条专武干部测试数据
    """
    print("🚀 开始生成100条专武干部测试数据...")
    print("=" * 60)

    # 创建照片保存目录
    upload_dir = project_root / "uploads" / "test" / "officer"
    upload_dir.mkdir(parents=True, exist_ok=True)
    print(f"📁 照片保存目录: {upload_dir}")

    # 生成数据统计
    success_count = 0
    failed_count = 0
    generated_officers = []

    for i in range(1, 101):
        try:
            print(f"\n🔄 正在生成第 {i} 条数据...")

            # 生成干部数据
            officer_data = generate_officer_data(i, upload_dir)

            # 验证数据
            errors = officer_service.validate_officer_data(officer_data)
            if errors:
                print(f"❌ 数据验证失败: {', '.join(errors)}")
                failed_count += 1
                continue

            # 保存到数据库
            new_officer = officer_service.create_officer(officer_data)

            # 记录成功信息
            generated_officers.append(
                {
                    "id": new_officer.id,
                    "name": new_officer.name,
                    "position": new_officer.position,
                    "photo_path": officer_data["photo"],
                }
            )

            success_count += 1
            print(
                f"✅ 成功生成: {new_officer.name} ({new_officer.position}) - ID: {new_officer.id}"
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
        "generated_officers": generated_officers,
    }

    # 保存报告
    report_path = project_root / "officer_generation_report.json"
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


if __name__ == "__main__":
    try:
        print("🏁 专武干部测试数据生成器")
        print("📋 本程序将生成100条带有随机头像的专武干部测试数据")
        print("⏱️ 预计需要2-3分钟时间...")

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
        success_count, failed_count = generate_100_officers()

        # 最终结果
        if success_count > 0:
            print(f"\n🚀 任务完成！成功生成了 {success_count} 条专武干部测试数据！")
            print("💡 现在您可以在专武干部管理页面中查看这些数据了。")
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
        print("💡 请将错误信息反馈给开发人员")
