"""
民兵装备器材登记簿测试数据生成器 - 生成80条测试数据
严格参考militia_equipment_register生成器，使用faker库生成随机数据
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
from app.services.militia_equipment_inventory_service import (
    militia_equipment_inventory_service,
)

# 初始化Faker，使用中文
fake = Faker("zh_CN")


def generate_equipment_inventory_data(inventory_id: int) -> dict:
    """
    生成单个装备器材登记记录的完整数据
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

    # 配发单位列表
    distribution_units = [
        "县人武部",
        "市人武部",
        "省军区装备部",
        "后勤保障部",
        "装备技术部",
        "军需供应站",
        "军械库",
        "后勤仓库",
        "装备维修站",
        "物资调配中心",
        "军事训练基地",
        "国防动员办公室",
        "民兵训练基地",
        "应急救援中心",
        "军民融合发展委员会",
        "国防科技工业局",
        "军工企业",
        "装备制造厂",
        "军品供应商",
        "后勤服务站",
    ]

    # 保管人列表 - 常见姓名
    custodians = [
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

    # 备注模板
    remarks_templates = [
        "装备状态良好，定期维护保养",
        "器材完好无损，妥善保管",
        "新配发装备，首次登记入册",
        "重要装备，严格管理制度",
        "应急救援器材，随时待命",
        "训练专用装备，专人负责",
        "防护器材，定期检查更新",
        "通信设备，保持良好状态",
        "医疗器械，确保有效期内",
        "工程工具，维护保养及时",
        "车辆装备，定期保养检修",
        "特种器材，专业人员操作",
        "集体装备，统一调配使用",
        "个人防护用品，按需发放",
        "季度检查合格，继续使用",
        "年度保养完成，状态良好",
    ]

    # 生成基本信息
    name = random.choice(equipment_names)

    # 生成配发单位
    distribution_unit = random.choice(distribution_units)

    # 生成配发时间（最近3年内的随机时间）
    distribution_time = fake.date_time_between(start_date="-3y", end_date="now")

    # 生成数量（1-100之间的随机数）
    quantity = random.randint(1, 100)

    # 选择保管人
    custodian = random.choice(custodians)

    # 生成备注
    remarks = random.choice(remarks_templates)

    # 有30%概率添加详细备注
    if random.random() < 0.3:
        details = [
            f"配发数量: {quantity}件",
            f"型号规格: {fake.bothify('##??-####')}",
            f"生产批次: {fake.date_between(start_date='-5y', end_date='-1y')}",
            f"责任人: {custodian}",
            f"存放位置: {fake.city()}仓库",
        ]
        remarks += f"。详细信息: {', '.join(details)}"

    # 返回完整数据
    return {
        "serial_number": inventory_id,
        "name": name,
        "distribution_unit": distribution_unit,
        "distribution_time": distribution_time,
        "quantity": quantity,
        "custodian": custodian,
        "remarks": remarks,
    }


def generate_80_equipment_inventories():
    """
    生成80条民兵装备器材登记簿测试数据
    """
    print("🚀 开始生成80条民兵装备器材登记簿测试数据...")
    print("=" * 60)

    # 初始化数据库
    print("📊 初始化数据库...")
    init_database()

    # 生成数据统计
    success_count = 0
    failed_count = 0
    generated_inventories = []

    for i in range(1, 81):
        try:
            print(f"\n🔄 正在生成第 {i} 条数据...")

            # 生成装备器材登记数据
            inventory_data = generate_equipment_inventory_data(i)

            # 保存到数据库
            new_inventory = militia_equipment_inventory_service.create_inventory(
                inventory_data
            )

            # 记录成功信息
            generated_inventories.append(
                {
                    "id": new_inventory.id,
                    "serial_number": new_inventory.serial_number,
                    "name": new_inventory.name,
                    "distribution_unit": new_inventory.distribution_unit,
                    "distribution_time": (
                        inventory_data.get("distribution_time").isoformat()
                        if inventory_data.get("distribution_time")
                        else None
                    ),
                    "quantity": new_inventory.quantity,
                    "custodian": new_inventory.custodian,
                }
            )

            success_count += 1
            print(
                f"✅ 成功生成: {new_inventory.name} (数量: {new_inventory.quantity}) - {new_inventory.distribution_unit} - {new_inventory.custodian} - ID: {new_inventory.id}"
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
        "generated_inventories": generated_inventories,
    }

    # 保存报告
    report_path = project_root / "militia_equipment_inventory_generation_report.json"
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
        unit_stats = {}
        custodian_stats = {}

        for inventory in generated_inventories:
            unit = inventory["distribution_unit"]
            custodian = inventory["custodian"]

            unit_stats[unit] = unit_stats.get(unit, 0) + 1
            custodian_stats[custodian] = custodian_stats.get(custodian, 0) + 1

        print(f"\n📋 数据分析:")
        print(f"   🏢 配发单位数量: {len(unit_stats)} 个")
        print(f"   👤 保管人数量: {len(custodian_stats)} 人")

        # 显示前5个配发单位
        top_units = sorted(unit_stats.items(), key=lambda x: x[1], reverse=True)[:5]
        print(f"   📊 主要配发单位:")
        for unit, count in top_units:
            print(f"      - {unit}: {count} 件")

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
            "distribution_unit": "县人武部",
            "distribution_time": datetime.now() - timedelta(days=30),
            "quantity": 20,
            "custodian": "张三",
            "remarks": "新配发装备，首次登记入册",
        },
        {
            "serial_number": 2,
            "name": "对讲机",
            "distribution_unit": "市人武部",
            "distribution_time": datetime.now() - timedelta(days=60),
            "quantity": 15,
            "custodian": "李四",
            "remarks": "通信设备，保持良好状态",
        },
        {
            "serial_number": 3,
            "name": "急救包",
            "distribution_unit": "后勤保障部",
            "distribution_time": datetime.now() - timedelta(days=90),
            "quantity": 10,
            "custodian": "王五",
            "remarks": "医疗器械，确保有效期内",
        },
        {
            "serial_number": 4,
            "name": "防弹衣",
            "distribution_unit": "装备技术部",
            "distribution_time": datetime.now() - timedelta(days=120),
            "quantity": 25,
            "custodian": "赵六",
            "remarks": "防护器材，定期检查更新",
        },
        {
            "serial_number": 5,
            "name": "野战炊具",
            "distribution_unit": "军需供应站",
            "distribution_time": datetime.now() - timedelta(days=150),
            "quantity": 8,
            "custodian": "孙七",
            "remarks": "炊事器材，维护保养及时",
        },
    ]

    success_count = 0
    failed_count = 0

    for i, data in enumerate(simple_data, 1):
        try:
            print(f"\n🔄 正在生成第 {i} 条数据: {data['name']}...")

            # 保存到数据库
            new_inventory = militia_equipment_inventory_service.create_inventory(data)
            success_count += 1

            print(
                f"✅ 成功生成: {new_inventory.name} - {new_inventory.distribution_unit} - {new_inventory.custodian}"
            )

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
    print("🏛️ 民兵装备器材登记簿测试数据生成器")
    print("=" * 60)
    print("💡 本程序将为民兵装备器材登记簿系统生成测试数据")
    print("🎯 生成数据包括：序号、名称、配发单位、配发时间、数量、保管人、备注等")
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
                success_count, failed_count = generate_80_equipment_inventories()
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
                f"\n🚀 任务完成！成功生成了 {success_count} 条民兵装备器材登记簿测试数据！"
            )
            print("💡 现在您可以在民兵装备器材登记簿页面中查看这些数据了。")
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
