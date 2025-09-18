"""
重要事项登记测试数据生成器
严格参考militia_equipment_inventory生成器模式
"""

import json
import random
import sys
from datetime import datetime
from pathlib import Path

# 添加项目根目录到Python路径
try:
    project_root = Path(__file__).parent.parent.parent
except NameError:
    project_root = Path.cwd()

sys.path.insert(0, str(project_root))

from app.database import init_database
from app.services.important_matter_record_service import important_matter_record_service


def generate_important_matter_record_data(record_id: int) -> dict:
    """生成单个重要事项登记的完整数据"""

    # 年份选择（最近3年）
    current_year = datetime.now().year
    years = [current_year - 2, current_year - 1, current_year]

    # 月份
    months = list(range(1, 13))

    # 周数
    weeks = list(range(1, 6))

    # 上级检查内容模板
    superior_inspection_templates = [
        """<h3>上级检查情况</h3>
<p><strong>检查单位：</strong>军分区领导</p>
<p><strong>检查内容：</strong>民兵训练工作开展情况</p>
<p><strong>检查结果：</strong>训练工作扎实有效，各项制度落实到位</p>
<p><strong>整改要求：</strong>进一步完善训练档案，提升训练质量</p>""",
        """<h3>检查工作纪要</h3>
<p><strong>检查时间：</strong>{year}年{month}月</p>
<p><strong>检查人员：</strong>省军区督导组</p>
<p><strong>检查重点：</strong>国防教育工作落实情况</p>
<p><strong>评估结果：</strong>工作开展有序，成效明显</p>""",
        """<h3>上级指导检查</h3>
<ul>
<li>检查了民兵组织建设情况</li>
<li>查看了装备管理和使用情况</li>
<li>听取了工作汇报</li>
<li>提出了指导性意见建议</li>
</ul>
<p><strong>总体评价：</strong>各项工作规范有序，符合要求</p>""",
        None,  # 表示本周无上级检查
    ]

    # 重要会议内容模板
    important_meeting_templates = [
        """<h3>重要会议记录</h3>
<p><strong>会议名称：</strong>年度军事训练工作会议</p>
<p><strong>参会人员：</strong>县委领导、人武部全体人员</p>
<p><strong>主要内容：</strong>
<ol>
<li>传达上级关于军事训练工作的指示精神</li>
<li>总结前期训练工作成果</li>
<li>部署下一阶段重点任务</li>
</ol>
</p>""",
        """<h3>专题会议纪要</h3>
<p><strong>会议主题：</strong>民兵建设工作推进会</p>
<p><strong>会议决定：</strong></p>
<ul>
<li>加强民兵队伍建设</li>
<li>完善训练计划安排</li>
<li>提升应急处置能力</li>
</ul>""",
        """<h3>工作例会</h3>
<p>本周召开了常规工作例会，主要议题包括：</p>
<ul>
<li>工作进展情况汇报</li>
<li>存在问题分析讨论</li>
<li>下周工作计划安排</li>
</ul>""",
        None,  # 表示本周无重要会议
    ]

    # 大项活动内容模板
    major_activity_templates = [
        """<h3>大项活动开展情况</h3>
<p><strong>活动名称：</strong>"八一"建军节庆祝活动</p>
<p><strong>活动时间：</strong>{year}年8月1日</p>
<p><strong>参与人员：</strong>全体民兵、退伍军人代表</p>
<p><strong>活动内容：</strong>
<ul>
<li>升国旗仪式</li>
<li>重温入伍誓词</li>
<li>表彰先进典型</li>
<li>文艺汇演</li>
</ul>
</p>""",
        """<h3>国防教育活动</h3>
<p><strong>活动主题：</strong>全民国防教育日宣传</p>
<p><strong>组织形式：</strong>专题讲座、展板宣传、知识竞赛</p>
<p><strong>覆盖范围：</strong>机关、学校、社区</p>
<p><strong>参与人数：</strong>约500人</p>""",
        """<h3>应急演练活动</h3>
<p>组织开展了综合应急演练活动：</p>
<ol>
<li><strong>演练科目：</strong>防汛抗旱、地震救援</li>
<li><strong>参演单位：</strong>民兵应急分队</li>
<li><strong>演练效果：</strong>检验了应急响应能力</li>
</ol>""",
        None,  # 表示本周无大项活动
    ]

    # 演训任务内容模板
    training_task_templates = [
        """<h3>演训任务执行情况</h3>
<p><strong>训练科目：</strong>基础军事技能训练</p>
<p><strong>训练时间：</strong>{year}年{month}月</p>
<p><strong>参训人员：</strong>基干民兵30人</p>
<p><strong>训练内容：</strong>
<ul>
<li>队列训练</li>
<li>体能训练</li>
<li>武器操作</li>
<li>战术基础</li>
</ul>
</p>
<p><strong>训练成果：</strong>全员合格，优良率达85%</p>""",
        """<h3>专业技能训练</h3>
<p><strong>训练专业：</strong>应急救援技能</p>
<p><strong>训练方式：</strong>理论学习 + 实操演练</p>
<p><strong>训练效果：</strong>提升了民兵应急救援能力</p>
<p><strong>考核情况：</strong>全部通过考核验收</p>""",
        """<h3>联合演练任务</h3>
<p>参与了上级组织的联合演练：</p>
<ol>
<li>演练背景：区域性自然灾害应对</li>
<li>我方任务：负责人员疏散和物资转移</li>
<li>完成情况：圆满完成各项任务</li>
</ol>""",
        None,  # 表示本周无演训任务
    ]

    # 生成随机数据
    year = random.choice(years)
    month = random.choice(months)
    week = random.choice(weeks)

    # 生成内容（有可能为空）
    superior_inspection = random.choice(superior_inspection_templates)
    if superior_inspection and "{year}" in superior_inspection:
        superior_inspection = superior_inspection.format(year=year, month=month)

    important_meeting = random.choice(important_meeting_templates)
    if important_meeting and "{year}" in important_meeting:
        important_meeting = important_meeting.format(year=year, month=month)

    major_activity = random.choice(major_activity_templates)
    if major_activity and "{year}" in major_activity:
        major_activity = major_activity.format(year=year, month=month)

    training_task = random.choice(training_task_templates)
    if training_task and "{year}" in training_task:
        training_task = training_task.format(year=year, month=month)

    return {
        "year": year,
        "month": month,
        "week": week,
        "superior_inspection": superior_inspection,
        "important_meeting": important_meeting,
        "major_activity": major_activity,
        "training_task": training_task,
    }


def generate_test_data(count: int = 20):
    """生成测试数据"""
    print(f"🚀 开始生成{count}条重要事项登记测试数据...")
    print("=" * 60)

    # 初始化数据库
    print("📊 初始化数据库...")
    init_database()

    success_count = 0
    failed_count = 0
    generated_records = []

    # 使用集合来避免重复的时间组合
    used_time_combinations = set()

    for i in range(1, count + 1):
        try:
            print(f"\n🔄 正在生成第 {i} 条数据...")

            # 最多尝试10次生成不重复的时间组合
            for attempt in range(10):
                record_data = generate_important_matter_record_data(i)
                time_key = (
                    record_data["year"],
                    record_data["month"],
                    record_data["week"],
                )

                if time_key not in used_time_combinations:
                    used_time_combinations.add(time_key)
                    break

                if attempt == 9:  # 最后一次尝试
                    print(f"⚠️ 第{i}条数据可能存在时间重复，仍然尝试创建...")

            # 保存到数据库
            new_record = important_matter_record_service.create_record(record_data)

            # 记录成功信息
            generated_records.append(
                {
                    "id": new_record.id,
                    "serial_number": new_record.serial_number,
                    "year": new_record.year,
                    "month": new_record.month,
                    "week": new_record.week,
                }
            )

            success_count += 1
            print(
                f"✅ 成功生成: {new_record.year}年{new_record.month}月第{new_record.week}周"
            )
            print(f"   - ID: {new_record.id}")

            # 每5条显示一次进度
            if i % 5 == 0:
                print(
                    f"📊 进度: {i}/{count} (成功: {success_count}, 失败: {failed_count})"
                )

        except Exception as e:
            print(f"❌ 第{i}条数据生成失败: {str(e)}")
            failed_count += 1
            continue

    # 生成完成报告
    report = {
        "generation_time": datetime.now().isoformat(),
        "total_requested": count,
        "success_count": success_count,
        "failed_count": failed_count,
        "success_rate": f"{(success_count/count)*100:.1f}%",
        "generated_records": generated_records,
    }

    # 保存报告
    report_path = project_root / "important_matter_record_generation_report.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    # 输出最终统计
    print("\n" + "=" * 60)
    print("🎯 数据生成完成!")
    print("=" * 60)
    print(f"📊 总计请求: {count} 条")
    print(f"✅ 成功生成: {success_count} 条")
    print(f"❌ 生成失败: {failed_count} 条")
    print(f"📈 成功率: {(success_count/count)*100:.1f}%")
    print(f"📄 详细报告: {report_path}")

    if success_count > 0:
        # 统计分析
        year_stats = {}
        month_stats = {}

        for record in generated_records:
            year = record["year"]
            month = record["month"]

            year_stats[year] = year_stats.get(year, 0) + 1
            month_stats[month] = month_stats.get(month, 0) + 1

        print(f"\n📋 数据分析:")
        print(f"   📅 涉及年份: {len(year_stats)} 个")
        print(f"   📅 涉及月份: {len(month_stats)} 个")

        # 显示年份分布
        print(f"   📊 年份分布:")
        for year in sorted(year_stats.keys()):
            print(f"      - {year}年: {year_stats[year]} 条")

    return success_count, failed_count


if __name__ == "__main__":
    print("🏛️ 重要事项登记测试数据生成器")
    print("=" * 60)
    print("💡 本程序将为重要事项登记系统生成测试数据")
    print("🎯 生成数据包括：年份、月份、周数、上级检查、重要会议、大项活动、演训任务等")
    print("=" * 60)

    try:
        success_count, failed_count = generate_test_data(15)  # 生成15条测试数据

        if success_count > 0:
            print(f"\n🚀 任务完成！成功生成了 {success_count} 条重要事项登记测试数据！")
            print("💡 现在您可以在重要事项登记页面中查看这些数据了。")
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
