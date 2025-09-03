"""
检查基干民兵数据生成结果
快速查看生成的测试数据
"""

import json
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

# 导入项目模块
from app.services.militia_service import militia_service


def check_generation_result():
    """检查基干民兵数据生成结果"""
    print("🔍 检查基干民兵数据生成结果")
    print("=" * 50)

    try:
        # 获取所有民兵数据
        all_militias = militia_service.get_all_militias()

        print(f"📊 数据库中总共有 {len(all_militias)} 条基干民兵数据")

        if len(all_militias) == 0:
            print("❌ 数据库中没有找到任何基干民兵数据")
            print("💡 请先运行 generate_100_militias.py 生成测试数据")
            return

        # 显示统计信息
        print("\n📈 数据统计:")

        # 按部职别统计
        position_stats = {}
        unit_stats = {}
        specialty_stats = {}

        for militia in all_militias:
            # 部职别统计
            position = militia.position or "未指定"
            position_stats[position] = position_stats.get(position, 0) + 1

            # 单位统计
            unit = militia.unit or "未指定"
            unit_stats[unit] = unit_stats.get(unit, 0) + 1

            # 专业特长统计
            specialty = militia.specialty or "未指定"
            specialty_stats[specialty] = specialty_stats.get(specialty, 0) + 1

        print("\n🏆 部职别分布:")
        for position, count in sorted(
            position_stats.items(), key=lambda x: x[1], reverse=True
        ):
            print(f"  {position}: {count} 人")

        print("\n🏢 单位分布:")
        for unit, count in sorted(unit_stats.items(), key=lambda x: x[1], reverse=True):
            print(f"  {unit}: {count} 人")

        print("\n🎯 专业特长分布:")
        for specialty, count in sorted(
            specialty_stats.items(), key=lambda x: x[1], reverse=True
        ):
            print(f"  {specialty}: {count} 人")

        # 显示最近生成的几条数据
        print("\n📋 最近生成的5条数据:")
        recent_militias = all_militias[:5]

        for i, militia in enumerate(recent_militias, 1):
            print(f"\n{i}. 【{militia.name}】")
            print(f"   部职别: {militia.position}")
            print(f"   单位: {militia.unit}")
            print(f"   专业特长: {militia.specialty}")
            print(f"   服役年限: {militia.service_years} 年")
            print(f"   联系方式: {militia.contact}")
            if militia.photo:
                photo_exists = Path(militia.photo).exists()
                print(f"   照片: {'✅ 存在' if photo_exists else '❌ 文件不存在'}")

        # 检查生成报告
        report_path = project_root / "militia_generation_report.json"
        if report_path.exists():
            print(f"\n📄 生成报告: {report_path}")
            try:
                with open(report_path, "r", encoding="utf-8") as f:
                    report = json.load(f)

                print(f"   生成时间: {report.get('generation_time', 'N/A')}")
                print(f"   请求总数: {report.get('total_requested', 'N/A')}")
                print(f"   成功数量: {report.get('success_count', 'N/A')}")
                print(f"   失败数量: {report.get('failed_count', 'N/A')}")
                print(f"   成功率: {report.get('success_rate', 'N/A')}")

            except Exception as e:
                print(f"   ❌ 读取报告失败: {e}")
        else:
            print("\n📄 未找到生成报告文件")

        print("\n" + "=" * 50)
        print("✅ 检查完成！")

    except Exception as e:
        print(f"❌ 检查过程中发生错误: {str(e)}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    check_generation_result()
