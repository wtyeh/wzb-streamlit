"""
民兵装备器材出入库登记本测试数据生成器 - 生成80条测试数据
严格参考普通民兵花名册生成器，使用faker库生成随机数据
"""

import json
import os
import random
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

from faker import Faker

# 添加项目根目录到Python路径
try:
    project_root = Path(__file__).parent.parent.parent
except NameError:
    # 如果__file__不存在，使用当前工作目录
    project_root = Path.cwd()

sys.path.insert(0, str(project_root))

from app.database import init_database
from app.services.militia_equipment_register_service import (
    militia_equipment_register_service,
)

# 初始化Faker，使用中文
fake = Faker("zh_CN")


def generate_equipment_register_data(register_id: int) -> dict:
    """
    生成单个装备器材出入库记录的完整数据
    """
    # 器材名称列表 - 民兵常用装备器材
    equipment_names = [
        # 基础装备
        "95式自动步枪",
        "81式自动步枪",
        "56式半自动步枪",
        "54式手枪",
        "92式手枪",
        "防弹衣",
        "钢盔",
        "作战靴",
        "迷彩服",
        "战术背心",
        # 通信装备
        "对讲机",
        "手持电台",
        "车载电台",
        "卫星电话",
        "信号弹",
        "信号旗",
        "哨子",
        "望远镜",
        "夜视仪",
        "测距仪",
        # 医疗救护
        "急救包",
        "担架",
        "止血带",
        "绷带",
        "消毒液",
        "医用口罩",
        "体温计",
        "血压计",
        "AED除颤仪",
        "氧气瓶",
        # 工程器材
        "铁锹",
        "镐头",
        "锤子",
        "钢丝钳",
        "电工刀",
        "手电筒",
        "应急灯",
        "发电机",
        "水泵",
        "救生绳",
        # 防护装备
        "防毒面具",
        "防化服",
        "安全帽",
        "护目镜",
        "防护手套",
        "雨衣",
        "雨靴",
        "救生衣",
        "安全带",
        "防滑鞋套",
        # 训练器材
        "训练弹",
        "靶纸",
        "计时器",
        "哨子",
        "训练旗",
        "标志锥",
        "障碍器材",
        "体能训练器",
        "射击支架",
        "训练手册",
        # 车辆装备
        "军用卡车",
        "越野车",
        "摩托车",
        "自行车",
        "橡皮艇",
        "救援车",
        "消防车",
        "救护车",
        "工程车",
        "运输车",
        # 帐篷器材
        "指挥帐篷",
        "野营帐篷",
        "医疗帐篷",
        "储物帐篷",
        "折叠桌椅",
        "行军床",
        "睡袋",
        "防潮垫",
        "野餐垫",
        "遮阳篷",
        # 炊事器材
        "野战炊具",
        "水壶",
        "饭盒",
        "燃气灶",
        "锅具套装",
        "餐具",
        "保温箱",
        "净水器",
        "储水桶",
        "垃圾袋",
    ]

    # 经办人列表 - 常见姓名
    handlers = [
        "张三",
        "李四",
        "王五",
        "赵六",
        "孙七",
        "周八",
        "吴九",
        "郑十",
        "陈明",
        "林强",
        "黄伟",
        "刘军",
        "杨勇",
        "朱华",
        "徐涛",
        "马超",
        "冯亮",
        "程鹏",
        "曹磊",
        "袁杰",
        "邓辉",
        "许峰",
        "傅斌",
        "沈剑",
        "卢健",
        "蒋龙",
        "蔡虎",
        "贾鹰",
        "丁豹",
        "薛狼",
        "叶豹",
        "阎虎",
    ]

    # 批准人列表 - 领导职务
    approvers = [
        "民兵连长",
        "副连长",
        "政治指导员",
        "装备主任",
        "训练参谋",
        "后勤主任",
        "安全员",
        "技术员",
        "管理员",
        "负责人",
        "队长",
        "副队长",
        "班长",
        "副班长",
        "组长",
    ]

    # 备注模板
    remarks_templates = [
        "装备状态良好，按时归还",
        "器材完好无损，使用正常",
        "训练专用装备，定期维护",
        "应急救援器材，随时待命",
        "新购置装备，首次使用",
        "维修后重新入库，性能正常",
        "季度检查合格，继续使用",
        "年度保养完成，状态良好",
        "临时借用装备，按期归还",
        "专项训练器材，专人负责",
        "重要装备，严格管理",
        "常用器材，正常流转",
        "备用装备，妥善保管",
        "特种器材，专业操作",
        "集体活动用品，统一管理",
    ]

    # 生成基本信息
    name = random.choice(equipment_names)

    # 生成出库时间（最近2年内的随机时间）
    outbound_time = fake.date_time_between(start_date="-2y", end_date="now")

    # 生成入库时间（出库时间之后的1-90天内，有20%概率为空表示尚未归还）
    if random.random() < 0.8:  # 80%概率已归还
        days_out = random.randint(1, 90)
        inbound_time = outbound_time + timedelta(days=days_out)
        # 确保入库时间不超过当前时间
        if inbound_time > datetime.now():
            inbound_time = None
    else:  # 20%概率尚未归还
        inbound_time = None

    # 生成数量（1-50之间的随机数）
    quantity = random.randint(1, 50)

    # 选择经办人和批准人
    handler = random.choice(handlers)
    approver = random.choice(approvers)

    # 生成备注
    remarks = random.choice(remarks_templates)

    # 有30%概率添加详细备注
    if random.random() < 0.3:
        details = [
            f"数量: {quantity}件",
            f"型号: {fake.bothify('##??-####')}",
            f"生产日期: {fake.date_between(start_date='-10y', end_date='-1y')}",
            f"责任人: {handler}",
        ]
        remarks += f"。详细信息: {', '.join(details)}"

    # 返回完整数据
    return {
        "serial_number": register_id,
        "name": name,
        "outbound_time": outbound_time,
        "inbound_time": inbound_time,
        "quantity": quantity,
        "handler": handler,
        "approver": approver,
        "remarks": remarks,
    }


def generate_80_equipment_registers():
    """
    生成80条民兵装备器材出入库登记测试数据
    """
    print("🚀 开始生成80条民兵装备器材出入库登记测试数据...")
    print("=" * 60)

    # 初始化数据库
    print("📊 初始化数据库...")
    init_database()

    # 生成数据统计
    success_count = 0
    failed_count = 0
    generated_registers = []

    for i in range(1, 81):
        try:
            print(f"\n🔄 正在生成第 {i} 条数据...")

            # 生成装备器材登记数据
            register_data = generate_equipment_register_data(i)

            # 保存到数据库
            new_register = militia_equipment_register_service.create_register(
                register_data
            )

            # 记录成功信息
            generated_registers.append(
                {
                    "id": new_register.id,
                    "serial_number": new_register.serial_number,
                    "name": new_register.name,
                    "outbound_time": (
                        register_data.get("outbound_time").isoformat()
                        if register_data.get("outbound_time")
                        else None
                    ),
                    "inbound_time": (
                        register_data.get("inbound_time").isoformat()
                        if register_data.get("inbound_time")
                        else None
                    ),
                    "quantity": new_register.quantity,
                    "handler": new_register.handler,
                    "approver": new_register.approver,
                }
            )

            success_count += 1
            status = "已归还" if new_register.inbound_time else "借出中"
            print(
                f"✅ 成功生成: {new_register.name} (数量: {new_register.quantity}) - {new_register.handler} - {status} - ID: {new_register.id}"
            )

            # 每10条显示一次进度
            if i % 10 == 0:
                print(f"📊 进度: {i}/80 (成功: {success_count}, 失败: {failed_count})")

        except Exception as e:
            print(f"❌ 第{i}条数据生成失败: {str(e)}")
            failed_count += 1
            continue

    # 生成完成报告
    report = {
        "generation_time": datetime.now().isoformat(),
        "total_requested": 80,
        "success_count": success_count,
        "failed_count": failed_count,
        "success_rate": f"{(success_count/80)*100:.1f}%",
        "generated_registers": generated_registers,
    }

    # 保存报告
    report_path = project_root / "militia_equipment_register_generation_report.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    # 输出最终统计
    print("\n" + "=" * 60)
    print("🎯 数据生成完成!")
    print("=" * 60)
    print(f"📊 总计请求: 80 条")
    print(f"✅ 成功生成: {success_count} 条")
    print(f"❌ 生成失败: {failed_count} 条")
    print(f"📈 成功率: {(success_count/80)*100:.1f}%")
    print(f"📄 详细报告: {report_path}")

    if success_count > 0:
        # 统计分析
        borrowed_count = len(
            [r for r in generated_registers if r["inbound_time"] is None]
        )
        returned_count = success_count - borrowed_count

        print(f"\n📋 数据分析:")
        print(f"   📤 借出中: {borrowed_count} 条")
        print(f"   📥 已归还: {returned_count} 条")
        print(f"   📊 归还率: {(returned_count/success_count)*100:.1f}%")

    return success_count, failed_count


def generate_simple_test_data():
    """
    生成简单测试数据 - 包含5条基础记录
    """
    print("🚀 开始生成5条简单测试数据...")
    print("=" * 40)

    # 初始化数据库
    print("📊 初始化数据库...")
    init_database()

    # 简单测试数据
    simple_data = [
        {
            "serial_number": 1,
            "name": "95式自动步枪",
            "outbound_time": datetime.now() - timedelta(days=7),
            "inbound_time": datetime.now() - timedelta(days=1),
            "quantity": 5,
            "handler": "张三",
            "approver": "民兵连长",
            "remarks": "训练专用装备，定期维护",
        },
        {
            "serial_number": 2,
            "name": "对讲机",
            "outbound_time": datetime.now() - timedelta(days=3),
            "inbound_time": None,  # 尚未归还
            "quantity": 10,
            "handler": "李四",
            "approver": "装备主任",
            "remarks": "应急通信器材，随时待命",
        },
        {
            "serial_number": 3,
            "name": "急救包",
            "outbound_time": datetime.now() - timedelta(days=14),
            "inbound_time": datetime.now() - timedelta(days=10),
            "quantity": 3,
            "handler": "王五",
            "approver": "后勤主任",
            "remarks": "医疗救护装备，按时归还",
        },
        {
            "serial_number": 4,
            "name": "防弹衣",
            "outbound_time": datetime.now() - timedelta(days=5),
            "inbound_time": None,  # 尚未归还
            "quantity": 8,
            "handler": "赵六",
            "approver": "安全员",
            "remarks": "重要防护装备，严格管理",
        },
        {
            "serial_number": 5,
            "name": "野战炊具",
            "outbound_time": datetime.now() - timedelta(days=21),
            "inbound_time": datetime.now() - timedelta(days=15),
            "quantity": 2,
            "handler": "孙七",
            "approver": "训练参谋",
            "remarks": "野外训练器材，维护良好",
        },
    ]

    success_count = 0
    failed_count = 0

    for i, data in enumerate(simple_data, 1):
        try:
            print(f"\n🔄 正在生成第 {i} 条数据: {data['name']}...")

            # 保存到数据库
            new_register = militia_equipment_register_service.create_register(data)
            success_count += 1

            status = "已归还" if new_register.inbound_time else "借出中"
            print(f"✅ 成功生成: {new_register.name} - {status}")

        except Exception as e:
            print(f"❌ 第{i}条数据生成失败: {str(e)}")
            failed_count += 1
            continue

    # 输出结果
    print("\n" + "=" * 40)
    print("🎯 简单测试数据生成完成!")
    print("=" * 40)
    print(f"📊 总计: 5 条")
    print(f"✅ 成功: {success_count} 条")
    print(f"❌ 失败: {failed_count} 条")

    return success_count, failed_count


if __name__ == "__main__":
    """
    主程序入口
    """
    print("🏛️ 民兵装备器材出入库登记本测试数据生成器")
    print("=" * 60)
    print("💡 本程序将为民兵装备器材出入库登记本系统生成测试数据")
    print("🎯 生成数据包括：器材名称、出入库时间、数量、经办人、批准人、备注等")
    print("=" * 60)

    try:
        # 询问用户选择
        print("\n📋 请选择生成模式:")
        print("1. 生成80条完整测试数据 (推荐)")
        print("2. 生成5条简单测试数据")
        print("3. 退出程序")

        while True:
            choice = input("\n👉 请输入选择 (1/2/3): ").strip()

            if choice == "1":
                print("\n🚀 您选择了生成80条完整测试数据")
                success_count, failed_count = generate_80_equipment_registers()
                break
            elif choice == "2":
                print("\n🚀 您选择了生成5条简单测试数据")
                success_count, failed_count = generate_simple_test_data()
                break
            elif choice == "3":
                print("\n👋 程序已退出，感谢使用！")
                sys.exit(0)
            else:
                print("❌ 无效选择，请输入 1、2 或 3")
                continue

        # 最终结果
        if success_count > 0:
            print(
                f"\n🚀 任务完成！成功生成了 {success_count} 条民兵装备器材出入库登记测试数据！"
            )
            print("💡 现在您可以在民兵装备器材出入库登记本页面中查看这些数据了。")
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
        traceback.print_exc()
        print("💡 请将错误信息反馈给开发人员")
