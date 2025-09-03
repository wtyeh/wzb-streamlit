"""
生成100条基干民兵测试数据
使用faker库生成随机数据，并为每个民兵生成随机头像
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
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

# 导入项目模块
from app.services.militia_service import militia_service

# 初始化Faker，使用中文
fake = Faker("zh_CN")


def create_random_avatar(name: str, photo_dir: Path, militia_id: int) -> str:
    """
    创建随机头像
    为每个民兵生成独特的头像图片
    """
    try:
        # 确保目录存在
        photo_dir.mkdir(parents=True, exist_ok=True)

        # 图片尺寸
        width, height = 300, 400

        # 随机背景颜色 - 更加军事化的颜色
        background_colors = [
            (34, 139, 34),  # 森林绿
            (85, 107, 47),  # 暗橄榄绿
            (128, 128, 0),  # 橄榄色
            (107, 142, 35),  # 橄榄绿
            (46, 125, 50),  # 深绿色
            (67, 160, 71),  # 绿色
            (76, 175, 80),  # 浅绿色
            (139, 195, 74),  # 浅绿色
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
            (34, 139, 34),  # 军绿色
            (85, 107, 47),  # 暗橄榄绿
            (128, 128, 0),  # 橄榄色
            (107, 142, 35),  # 橄榄绿
        ]
        uniform_color = random.choice(uniform_colors)

        shirt_top = head_bottom - 30
        shirt_bbox = [head_margin - 20, shirt_top, width - head_margin + 20, height]
        draw.rectangle(shirt_bbox, fill=uniform_color)

        # 添加军装领子
        collar_color = tuple(max(0, c - 30) for c in uniform_color)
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

        # 添加肩章
        epaulet_color = (255, 215, 0)  # 金色
        # 左肩章
        draw.rectangle(
            [head_margin - 15, shirt_top + 5, head_margin + 5, shirt_top + 25],
            fill=epaulet_color,
            outline=(0, 0, 0),
        )
        # 右肩章
        draw.rectangle(
            [
                width - head_margin - 5,
                shirt_top + 5,
                width - head_margin + 15,
                shirt_top + 25,
            ],
            fill=epaulet_color,
            outline=(0, 0, 0),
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
        filename = f"militia_{militia_id:03d}_{name.replace(' ', '_')}.jpg"
        photo_path = photo_dir / filename
        image.save(photo_path, "JPEG", quality=90)

        return str(photo_path)

    except Exception as e:
        print(f"创建头像失败: {e}")
        return None


def generate_militia_data(militia_id: int, upload_dir: Path) -> dict:
    """
    生成单个民兵的完整数据
    """
    # 部职别列表 - 基干民兵的职务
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
        "侦察班",
        "狙击班",
        "爆破班",
        "医疗班",
        "炊事班",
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
        "装备维修",
        "地图识别",
        "战术指挥",
        "体能训练",
        "政治教育",
    ]

    # 生成基本信息
    name = fake.name()
    position = random.choice(positions)
    unit = random.choice(units)

    # 生成日期 - 确保合理的年龄和服役时间
    birth_date = fake.date_of_birth(minimum_age=18, maximum_age=45)

    # 入伍时间应该在出生后的合理年龄
    min_enlist_age = 18  # 最小入伍年龄
    max_service_years = min(10, 2024 - birth_date.year - min_enlist_age)  # 最多服役10年

    if max_service_years > 0:
        service_years = random.randint(1, max_service_years)
        enlist_date = date(
            2024 - service_years, random.randint(1, 12), random.randint(1, 28)
        )
    else:
        enlist_date = fake.date_between(start_date="-3y", end_date="today")
        service_years = max(1, 2024 - enlist_date.year)

    # 生成联系方式
    contact = fake.phone_number()
    address = fake.address()

    # 生成身份证号
    id_number = fake.ssn()

    # 生成专业特长
    specialty = random.choice(specialties)

    # 生成详细的训练记录
    training_records = [
        f"{name}同志于{enlist_date.year}年{enlist_date.month}月入伍，在{unit}担任{position}，专业特长为{specialty}。",
        f"在{service_years}年的服役期间，积极参与各类军事训练，表现优秀，多次获得嘉奖。",
        f"参加过{random.randint(3, 15)}次重要军事演习和实战训练，在实战中锻炼了过硬的军事技能。",
        f"在担任{position}期间，认真履行职责，团结战友，服从命令，展现了良好的军人素质。",
        f"定期参加体能训练、战术训练、专业技能训练等，各项考核成绩优良，是部队的骨干力量。",
        f"曾参与抗洪抢险、森林火灾扑救、地震救援等{random.randint(2, 8)}次重大应急任务，表现突出。",
        f"在{specialty}专业领域有着丰富的实战经验，多次在军事比武竞赛中取得优异成绩。",
        f"积极参加政治学习和思想教育活动，思想觉悟高，政治立场坚定，是党和人民信赖的好战士。",
    ]

    # 生成照片
    photo_path = create_random_avatar(name, upload_dir, militia_id)

    # 返回完整数据
    return {
        "name": name,
        "photo": photo_path,
        "birth_date": birth_date,
        "id_number": id_number,
        "position": position,
        "unit": unit,
        "contact": contact,
        "address": address,
        "enlist_date": enlist_date,
        "service_years": service_years,
        "specialty": specialty,
        "training_record": random.choice(training_records),
    }


def generate_100_militias():
    """
    生成100条基干民兵测试数据
    """
    print("🚀 开始生成100条基干民兵测试数据...")
    print("=" * 60)

    # 创建照片保存目录
    upload_dir = project_root / "uploads" / "test" / "militia"
    upload_dir.mkdir(parents=True, exist_ok=True)
    print(f"📁 照片保存目录: {upload_dir}")

    # 生成数据统计
    success_count = 0
    failed_count = 0
    generated_militias = []

    for i in range(1, 101):
        try:
            print(f"\n🔄 正在生成第 {i} 条数据...")

            # 生成民兵数据
            militia_data = generate_militia_data(i, upload_dir)

            # 验证数据
            errors = militia_service.validate_militia_data(militia_data)
            if errors:
                print(f"❌ 数据验证失败: {', '.join(errors)}")
                failed_count += 1
                continue

            # 保存到数据库
            new_militia = militia_service.create_militia(militia_data)

            # 记录成功信息
            generated_militias.append(
                {
                    "id": new_militia.id,
                    "name": new_militia.name,
                    "position": new_militia.position,
                    "unit": new_militia.unit,
                    "photo_path": militia_data["photo"],
                }
            )

            success_count += 1
            print(
                f"✅ 成功生成: {new_militia.name} ({new_militia.position}) - {new_militia.unit} - ID: {new_militia.id}"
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
        "generated_militias": generated_militias,
    }

    # 保存报告
    report_path = project_root / "militia_generation_report.json"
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
        print("🏁 基干民兵测试数据生成器")
        print("📋 本程序将生成100条带有随机头像的基干民兵测试数据")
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
        success_count, failed_count = generate_100_militias()

        # 最终结果
        if success_count > 0:
            print(f"\n🚀 任务完成！成功生成了 {success_count} 条基干民兵测试数据！")
            print("💡 现在您可以在基干民兵管理页面中查看这些数据了。")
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
