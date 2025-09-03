"""
检查基干民兵数据生成结果（简化版，无Emoji）
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

# 导入项目模块
from app.services.militia_service import militia_service


def check_generation_result():
    """检查基干民兵数据生成结果"""
    print("检查基干民兵数据生成结果")
    print("=" * 50)

    try:
        # 获取所有民兵数据
        all_militias = militia_service.get_all_militias()

        print(f"数据库中总共有 {len(all_militias)} 条基干民兵数据")

        if len(all_militias) == 0:
            print("数据库中没有找到任何基干民兵数据")
            print("请先运行 generate_simple_test_data.py 生成测试数据")
            return

        # 显示统计信息
        print("\n数据统计:")

        # 按部职别统计
        position_stats = {}
        unit_stats = {}

        for militia in all_militias:
            # 部职别统计
            position = militia.position or "未指定"
            position_stats[position] = position_stats.get(position, 0) + 1

            # 单位统计
            unit = militia.unit or "未指定"
            unit_stats[unit] = unit_stats.get(unit, 0) + 1

        print("\n部职别分布:")
        for position, count in sorted(
            position_stats.items(), key=lambda x: x[1], reverse=True
        ):
            print(f"  {position}: {count} 人")

        print("\n单位分布:")
        for unit, count in sorted(unit_stats.items(), key=lambda x: x[1], reverse=True):
            print(f"  {unit}: {count} 人")

        # 显示最近生成的几条数据
        print("\n最近生成的5条数据:")
        recent_militias = all_militias[:5]

        for i, militia in enumerate(recent_militias, 1):
            print(f"\n{i}. 【{militia.name}】")
            print(f"   部职别: {militia.position}")
            print(f"   单位: {militia.unit}")
            print(f"   专业特长: {militia.specialty}")
            print(f"   服役年限: {militia.service_years} 年")
            print(f"   联系方式: {militia.contact}")

        print("\n" + "=" * 50)
        print("检查完成！")

    except Exception as e:
        print(f"检查过程中发生错误: {str(e)}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    check_generation_result()
