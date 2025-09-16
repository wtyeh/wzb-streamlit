"""
民兵装备器材出入库登记本测试数据生成器 - 简单版本（直接生成5条测试数据）
"""

import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

# 添加项目根目录到Python路径
try:
    project_root = Path(__file__).parent.parent.parent
except NameError:
    project_root = Path.cwd()

sys.path.insert(0, str(project_root))

from app.database import init_database
from app.services.militia_equipment_register_service import (
    militia_equipment_register_service,
)


def generate_simple_test_data():
    """
    生成简单测试数据 - 包含5条基础记录
    """
    print("🚀 开始生成5条民兵装备器材出入库登记测试数据...")
    print("=" * 50)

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
            print(
                f"✅ 成功生成: {new_register.name} (数量: {new_register.quantity}) - {status} - ID: {new_register.id}"
            )

        except Exception as e:
            print(f"❌ 第{i}条数据生成失败: {str(e)}")
            failed_count += 1
            continue

    # 输出结果
    print("\n" + "=" * 50)
    print("🎯 测试数据生成完成!")
    print("=" * 50)
    print(f"📊 总计: 5 条")
    print(f"✅ 成功: {success_count} 条")
    print(f"❌ 失败: {failed_count} 条")

    if success_count > 0:
        borrowed_count = len(
            [d for d in simple_data[:success_count] if d["inbound_time"] is None]
        )
        returned_count = success_count - borrowed_count

        print(f"\n📋 数据分析:")
        print(f"   📤 借出中: {borrowed_count} 条")
        print(f"   📥 已归还: {returned_count} 条")
        print(f"   📊 归还率: {(returned_count/success_count)*100:.1f}%")

        print(
            f"\n🚀 任务完成！成功生成了 {success_count} 条民兵装备器材出入库登记测试数据！"
        )
        print("💡 现在您可以在民兵装备器材出入库登记本页面中查看这些数据了。")

    return success_count, failed_count


if __name__ == "__main__":
    try:
        generate_simple_test_data()
    except Exception as e:
        print(f"\n💥 程序运行时发生错误: {str(e)}")
        import traceback

        traceback.print_exc()
        import traceback

        traceback.print_exc()
