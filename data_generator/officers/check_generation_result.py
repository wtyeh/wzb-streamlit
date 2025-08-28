import json
from pathlib import Path

# 读取生成报告
report_path = Path("officer_generation_report.json")
if report_path.exists():
    with open(report_path, "r", encoding="utf-8") as f:
        report = json.load(f)

    print("🎯 专武干部数据生成完成报告")
    print("=" * 50)
    print(f"📅 生成时间: {report['generation_time']}")
    print(f"📊 总计请求: {report['total_requested']} 条")
    print(f"✅ 成功生成: {report['success_count']} 条")
    print(f"❌ 生成失败: {report['failed_count']} 条")
    print(f"📈 成功率: {report['success_rate']}")
    print(f"📁 照片目录: {report['photo_directory']}")
    print("=" * 50)

    # 统计职务分布
    positions = {}
    for officer in report["generated_officers"]:
        pos = officer["position"]
        positions[pos] = positions.get(pos, 0) + 1

    print("📋 职务分布:")
    for pos, count in positions.items():
        print(f"  • {pos}: {count} 人")

    print(f"\n🎉 恭喜！已成功生成 {report['success_count']} 条专武干部测试数据！")
    print("💡 现在您可以在专武干部管理页面中查看这些数据了。")
else:
    print("❌ 未找到生成报告文件")
