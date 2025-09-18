"""
重要事项登记测试数据生成器 - 生成50条测试数据
严格参考militia_equipment_inventory生成器，使用faker库生成随机数据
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
from app.services.important_matter_record_service import important_matter_record_service

# 初始化Faker，使用中文
fake = Faker("zh_CN")


def generate_important_matter_record_data(record_id: int) -> dict:
    """
    生成单个重要事项登记记录的完整数据
    """
    # 年份选择（最近3年）
    current_year = datetime.now().year
    years = [current_year - 2, current_year - 1, current_year]

    # 月份
    months = list(range(1, 13))

    # 周数
    weeks = list(range(1, 6))

    # 上级检查内容模板 - 丰富的HTML格式内容
    superior_inspection_templates = [
        """<h3>上级检查情况汇报</h3>
<p><strong>检查单位：</strong>军分区领导小组</p>
<p><strong>检查时间：</strong>{year}年{month}月第{week}周</p>
<p><strong>检查内容：</strong>民兵训练工作开展情况、装备管理使用情况</p>
<p><strong>检查结果：</strong>训练工作扎实有效，各项制度落实到位，装备管理规范</p>
<p><strong>整改要求：</strong>进一步完善训练档案，提升训练质量和实战化水平</p>
<p><strong>后续措施：</strong>制定整改计划，明确责任人和完成时限</p>""",
        """<h3>省军区督导检查</h3>
<p><strong>督导组成员：</strong>省军区司令部、政治工作部相关人员</p>
<p><strong>检查重点：</strong>国防教育工作落实情况</p>
<p><strong>检查方式：</strong>听取汇报、查看资料、实地检查</p>
<p><strong>评估结果：</strong>工作开展有序，成效明显，符合上级要求</p>
<p><strong>表扬事项：</strong>组织建设规范、训练成果突出、资料档案完整</p>
<p><strong>改进建议：</strong>加强信息化建设，提高工作效率</p>""",
        """<h3>年度综合检查评估</h3>
<ul>
<li><strong>组织建设方面：</strong>民兵组织健全，人员配备到位</li>
<li><strong>训练工作方面：</strong>训练计划科学，训练质量不断提升</li>
<li><strong>装备管理方面：</strong>装备保管良好，使用规范有序</li>
<li><strong>制度建设方面：</strong>各项制度完善，执行情况良好</li>
</ul>
<p><strong>总体评价：</strong>各项工作规范有序，达到优秀标准</p>
<p><strong>经验做法：</strong>建立了科学的管理体系，形成了良好的工作机制</p>""",
        """<h3>专项工作检查</h3>
<p>本次检查重点关注以下方面：</p>
<ol>
<li>应急处置能力建设情况</li>
<li>民兵技能训练开展情况</li>
<li>装备器材维护保养情况</li>
<li>安全管理制度执行情况</li>
</ol>
<p><strong>检查结论：</strong>整体工作水平较高，个别环节需要进一步加强</p>
<p><strong>下步要求：</strong>继续保持良好态势，在薄弱环节上下功夫</p>""",
        None,  # 20%概率本周无上级检查
    ]

    # 重要会议内容模板
    important_meeting_templates = [
        """<h3>年度军事训练工作会议</h3>
<p><strong>会议时间：</strong>{year}年{month}月</p>
<p><strong>主持人：</strong>县委常委、人武部政委</p>
<p><strong>参会人员：</strong>县委领导、人武部全体人员、各乡镇武装部长</p>
<p><strong>会议议程：</strong></p>
<ol>
<li>传达上级关于军事训练工作的指示精神</li>
<li>总结前期训练工作成果和经验</li>
<li>分析当前面临的形势和任务</li>
<li>部署下一阶段重点工作任务</li>
</ol>
<p><strong>会议决定：</strong>加大训练投入，提升训练质量，确保完成年度训练任务</p>""",
        """<h3>民兵建设工作推进会</h3>
<p><strong>会议主题：</strong>推进新时代民兵建设高质量发展</p>
<p><strong>会议内容：</strong></p>
<ul>
<li>学习贯彻上级有关民兵建设的重要指示</li>
<li>分析民兵建设面临的新形势新要求</li>
<li>研究部署重点工作任务</li>
<li>交流经验做法，查找存在问题</li>
</ul>
<p><strong>会议决定：</strong></p>
<ul>
<li>加强民兵队伍建设，优化人员结构</li>
<li>完善训练计划安排，提升训练水平</li>
<li>提升应急处置能力，确保拉得出、用得上</li>
</ul>""",
        """<h3>党委议军会议</h3>
<p><strong>会议性质：</strong>县委常委会专题研究国防建设工作</p>
<p><strong>与会人员：</strong>县委常委班子成员、人武部班子成员</p>
<p><strong>主要议题：</strong></p>
<ol>
<li>听取国防动员和民兵建设工作汇报</li>
<li>研究解决国防建设中的重点难点问题</li>
<li>部署下一步重点工作</li>
</ol>
<p><strong>会议成果：</strong>进一步统一了思想认识，明确了工作方向，解决了实际问题</p>""",
        """<h3>季度工作例会</h3>
<p>本季度工作例会主要内容：</p>
<ul>
<li><strong>工作汇报：</strong>各部门汇报本季度工作完成情况</li>
<li><strong>问题分析：</strong>深入分析存在的困难和问题</li>
<li><strong>经验交流：</strong>分享好的做法和经验</li>
<li><strong>任务部署：</strong>明确下季度重点工作任务</li>
</ul>
<p><strong>会议要求：</strong>各部门要认真落实会议精神，确保各项工作落到实处</p>""",
        None,  # 20%概率本周无重要会议
    ]

    # 大项活动内容模板
    major_activity_templates = [
        """<h3>"八一"建军节庆祝活动</h3>
<p><strong>活动时间：</strong>{year}年8月1日</p>
<p><strong>活动地点：</strong>县人武部营区</p>
<p><strong>参与人员：</strong>全体现役军人、文职人员、民兵代表、退伍军人代表</p>
<p><strong>活动内容：</strong></p>
<ul>
<li>庄严的升国旗仪式</li>
<li>重温军人誓词活动</li>
<li>表彰先进单位和个人</li>
<li>文艺演出和体育比赛</li>
<li>座谈交流和联谊活动</li>
</ul>
<p><strong>活动效果：</strong>进一步激发了大家的爱国热情和使命担当</p>""",
        """<h3>应急演练活动</h3>
<p><strong>演练主题：</strong>防汛抗洪应急救援演练</p>
<p><strong>演练时间：</strong>{year}年{month}月</p>
<p><strong>参演单位：</strong>县应急管理局、消防救援大队、人武部民兵</p>
<p><strong>演练科目：</strong></p>
<ol>
<li>应急集结和快速机动</li>
<li>险情侦察和情况处置</li>
<li>人员搜救和医疗救护</li>
<li>物资转移和安全保障</li>
</ol>
<p><strong>演练成果：</strong>检验了应急预案，锻炼了救援队伍，提升了实战能力</p>""",
        """<h3>国防教育宣传活动</h3>
<p><strong>活动主题：</strong>全民国防教育日宣传活动</p>
<p><strong>活动形式：</strong>多种形式相结合的综合性宣传</p>
<p><strong>具体安排：</strong></p>
<ul>
<li>在学校开展国防教育讲座</li>
<li>在广场举办国防知识展览</li>
<li>组织观看国防教育影片</li>
<li>开展军事技能体验活动</li>
</ul>
<p><strong>活动效果：</strong>提高了全民国防意识，营造了关心支持国防建设的浓厚氛围</p>""",
        """<h3>征兵宣传动员活动</h3>
<p><strong>活动目的：</strong>做好年度征兵宣传动员工作</p>
<p><strong>活动内容：</strong></p>
<ol>
<li>召开征兵工作动员大会</li>
<li>深入学校开展征兵宣传</li>
<li>组织优秀退伍军人现身说法</li>
<li>开展征兵政策咨询服务</li>
</ol>
<p><strong>宣传重点：</strong>征兵政策、军人待遇、成长成才、就业安置等</p>
<p><strong>活动成效：</strong>营造了浓厚的征兵氛围，为完成征兵任务奠定了基础</p>""",
        None,  # 20%概率本周无大项活动
    ]

    # 演训任务内容模板
    training_task_templates = [
        """<h3>基础军事训练</h3>
<p><strong>训练时间：</strong>{year}年{month}月第{week}周</p>
<p><strong>参训人员：</strong>基干民兵30人</p>
<p><strong>训练科目：</strong></p>
<ul>
<li>队列训练：立正、稍息、转法、齐步走等基础动作</li>
<li>体能训练：长跑、俯卧撑、仰卧起坐等基础体能</li>
<li>战术训练：基础战术动作、小组协同配合</li>
<li>武器装备：武器基本知识、保养维护</li>
</ul>
<p><strong>训练效果：</strong>参训人员军事素质得到明显提升，为后续训练奠定了基础</p>""",
        """<h3>专业技能训练</h3>
<p><strong>训练专业：</strong>通信、医疗、工程、运输等专业</p>
<p><strong>训练内容：</strong></p>
<ol>
<li>通信专业：电台操作、密码通信、野战通信</li>
<li>医疗专业：战伤救护、卫生防疫、心理疏导</li>
<li>工程专业：工程机械操作、障碍构筑、道路抢修</li>
<li>运输专业：车辆驾驶、装载固定、应急运输</li>
</ol>
<p><strong>训练标准：</strong>按照专业技能标准要求，确保人人过关</p>
<p><strong>考核结果：</strong>95%的参训人员达到合格以上标准</p>""",
        """<h3>联合训练演习</h3>
<p><strong>演习代号：</strong>"护民-{year}"联合演习</p>
<p><strong>参演力量：</strong>县人武部、公安、消防、医疗等多部门</p>
<p><strong>演习背景：</strong>模拟突发自然灾害应急处置</p>
<p><strong>演习阶段：</strong></p>
<ul>
<li>第一阶段：应急响应和力量集结</li>
<li>第二阶段：现场救援和医疗救护</li>
<li>第三阶段：后勤保障和善后处置</li>
</ul>
<p><strong>演习成果：</strong>检验了应急处置能力，加强了部门间协作配合</p>""",
        """<h3>夜间训练</h3>
<p><strong>训练目的：</strong>提升民兵夜间作战和应急处置能力</p>
<p><strong>训练项目：</strong></p>
<ol>
<li>夜间行军：负重行军、夜间定向</li>
<li>夜间警戒：哨兵执勤、巡逻警戒</li>
<li>夜间通信：夜间通信联络、信号识别</li>
<li>夜间救援：夜间搜救、紧急救护</li>
</ol>
<p><strong>安全措施：</strong>制定详细安全预案，配备必要防护装备</p>
<p><strong>训练评估：</strong>参训人员夜间作战能力得到有效锻炼</p>""",
        None,  # 20%概率本周无演训任务
    ]

    # 生成基本时间信息
    year = random.choice(years)
    month = random.choice(months)
    week = random.choice(weeks)

    # 随机选择内容（有20%概率为空）
    superior_inspection = random.choice(superior_inspection_templates)
    if superior_inspection and (
        "{year}" in superior_inspection
        or "{month}" in superior_inspection
        or "{week}" in superior_inspection
    ):
        superior_inspection = superior_inspection.format(
            year=year, month=month, week=week
        )

    important_meeting = random.choice(important_meeting_templates)
    if important_meeting and (
        "{year}" in important_meeting
        or "{month}" in important_meeting
        or "{week}" in important_meeting
    ):
        important_meeting = important_meeting.format(year=year, month=month, week=week)

    major_activity = random.choice(major_activity_templates)
    if major_activity and (
        "{year}" in major_activity
        or "{month}" in major_activity
        or "{week}" in major_activity
    ):
        major_activity = major_activity.format(year=year, month=month, week=week)

    training_task = random.choice(training_task_templates)
    if training_task and (
        "{year}" in training_task
        or "{month}" in training_task
        or "{week}" in training_task
    ):
        training_task = training_task.format(year=year, month=month, week=week)

    # 返回完整数据
    return {
        "year": year,
        "month": month,
        "week": week,
        "superior_inspection": superior_inspection,
        "important_meeting": important_meeting,
        "major_activity": major_activity,
        "training_task": training_task,
    }


def generate_50_important_matter_records():
    """
    生成50条重要事项登记测试数据
    """
    print("🚀 开始生成50条重要事项登记测试数据...")
    print("=" * 60)

    # 初始化数据库
    print("📊 初始化数据库...")
    init_database()

    # 生成数据统计
    success_count = 0
    failed_count = 0
    generated_records = []

    # 使用集合来避免重复的时间组合
    used_time_combinations = set()

    for i in range(1, 51):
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
                    "has_superior_inspection": bool(new_record.superior_inspection),
                    "has_important_meeting": bool(new_record.important_meeting),
                    "has_major_activity": bool(new_record.major_activity),
                    "has_training_task": bool(new_record.training_task),
                }
            )

            success_count += 1
            contents = []
            if new_record.superior_inspection:
                contents.append("上级检查")
            if new_record.important_meeting:
                contents.append("重要会议")
            if new_record.major_activity:
                contents.append("大项活动")
            if new_record.training_task:
                contents.append("演训任务")

            content_str = "、".join(contents) if contents else "无内容"

            print(
                f"✅ 成功生成: {new_record.year}年{new_record.month}月第{new_record.week}周 - 包含: {content_str} - ID: {new_record.id}"
            )

            # 每10条显示一次进度
            if i % 10 == 0:
                print(f"📊 进度: {i}/50 (成功: {success_count}, 失败: {failed_count})")

        except Exception as e:
            print(f"❌ 第{i}条数据生成失败: {str(e)}")
            failed_count += 1
            continue

    # 生成完成报告
    report = {
        "generation_time": datetime.now().isoformat(),
        "total_requested": 50,
        "success_count": success_count,
        "failed_count": failed_count,
        "success_rate": f"{(success_count/50)*100:.1f}%",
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
    print(f"📊 总计请求: 50 条")
    print(f"✅ 成功生成: {success_count} 条")
    print(f"❌ 生成失败: {failed_count} 条")
    print(f"📈 成功率: {(success_count/50)*100:.1f}%")
    print(f"📄 详细报告: {report_path}")

    if success_count > 0:
        # 统计分析
        year_stats = {}
        month_stats = {}
        content_stats = {
            "superior_inspection": 0,
            "important_meeting": 0,
            "major_activity": 0,
            "training_task": 0,
        }

        for record in generated_records:
            year = record["year"]
            month = record["month"]

            year_stats[year] = year_stats.get(year, 0) + 1
            month_stats[month] = month_stats.get(month, 0) + 1

            if record["has_superior_inspection"]:
                content_stats["superior_inspection"] += 1
            if record["has_important_meeting"]:
                content_stats["important_meeting"] += 1
            if record["has_major_activity"]:
                content_stats["major_activity"] += 1
            if record["has_training_task"]:
                content_stats["training_task"] += 1

        print(f"\n📋 数据分析:")
        print(f"   📅 涉及年份数量: {len(year_stats)} 个")
        print(f"   📅 涉及月份数量: {len(month_stats)} 个")

        # 显示年份分布
        print(f"   📊 年份分布:")
        for year in sorted(year_stats.keys()):
            print(f"      - {year}年: {year_stats[year]} 条")

        # 显示内容统计
        print(f"   📋 内容统计:")
        print(f"      - 上级检查: {content_stats['superior_inspection']} 条")
        print(f"      - 重要会议: {content_stats['important_meeting']} 条")
        print(f"      - 大项活动: {content_stats['major_activity']} 条")
        print(f"      - 演训任务: {content_stats['training_task']} 条")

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
    current_year = datetime.now().year
    simple_data = [
        {
            "year": current_year,
            "month": 1,
            "week": 1,
            "superior_inspection": """<h3>新年首次检查</h3>
<p><strong>检查单位：</strong>军分区领导</p>
<p><strong>检查内容：</strong>年度工作开展情况</p>
<p><strong>检查结果：</strong>各项工作准备充分，开局良好</p>""",
            "important_meeting": None,
            "major_activity": """<h3>新年慰问活动</h3>
<p><strong>活动内容：</strong>慰问驻军部队和民兵</p>
<p><strong>参与人员：</strong>县领导、人武部全体人员</p>""",
            "training_task": None,
        },
        {
            "year": current_year,
            "month": 2,
            "week": 1,
            "superior_inspection": None,
            "important_meeting": """<h3>季度工作会议</h3>
<p><strong>会议主题：</strong>部署第一季度重点工作</p>
<p><strong>主要决定：</strong>加强民兵队伍建设，提升训练质量</p>""",
            "major_activity": None,
            "training_task": """<h3>冬季体能训练</h3>
<p><strong>训练内容：</strong>体能基础训练、耐寒训练</p>
<p><strong>参训人员：</strong>基干民兵25人</p>""",
        },
        {
            "year": current_year,
            "month": 3,
            "week": 2,
            "superior_inspection": """<h3>春季工作检查</h3>
<p><strong>检查重点：</strong>训练计划执行情况</p>
<p><strong>检查结果：</strong>训练工作有序开展</p>""",
            "important_meeting": None,
            "major_activity": """<h3>植树节活动</h3>
<p><strong>活动地点：</strong>营区绿化区域</p>
<p><strong>参与人员：</strong>全体人员</p>""",
            "training_task": None,
        },
        {
            "year": current_year - 1,
            "month": 12,
            "week": 4,
            "superior_inspection": None,
            "important_meeting": """<h3>年终总结会议</h3>
<p><strong>会议内容：</strong>总结全年工作，表彰先进</p>
<p><strong>会议成果：</strong>明确下年度工作方向</p>""",
            "major_activity": None,
            "training_task": """<h3>年终考核训练</h3>
<p><strong>考核内容：</strong>体能、技能、理论综合考核</p>
<p><strong>考核结果：</strong>整体水平较高</p>""",
        },
        {
            "year": current_year - 1,
            "month": 8,
            "week": 1,
            "superior_inspection": None,
            "important_meeting": None,
            "major_activity": """<h3>"八一"建军节庆祝</h3>
<p><strong>活动内容：</strong>升国旗、文艺演出、座谈交流</p>
<p><strong>活动效果：</strong>增强了军民团结</p>""",
            "training_task": """<h3>夏季军事训练</h3>
<p><strong>训练重点：</strong>高温环境下的体能训练</p>
<p><strong>训练成果：</strong>提升了实战能力</p>""",
        },
    ]

    success_count = 0
    failed_count = 0

    for i, data in enumerate(simple_data, 1):
        try:
            print(
                f"\n🔄 正在生成第 {i} 条数据: {data['year']}年{data['month']}月第{data['week']}周..."
            )

            # 保存到数据库
            new_record = important_matter_record_service.create_record(data)
            success_count += 1

            contents = []
            if new_record.superior_inspection:
                contents.append("上级检查")
            if new_record.important_meeting:
                contents.append("重要会议")
            if new_record.major_activity:
                contents.append("大项活动")
            if new_record.training_task:
                contents.append("演训任务")

            content_str = "、".join(contents) if contents else "无内容"

            print(
                f"✅ 成功生成: {new_record.year}年{new_record.month}月第{new_record.week}周 - 包含: {content_str}"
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
    print("🏛️ 重要事项登记测试数据生成器")
    print("=" * 60)
    print("💡 本程序将为重要事项登记系统生成测试数据")
    print("🎯 生成数据包括：年份、月份、周数、上级检查、重要会议、大项活动、演训任务等")
    print("=" * 60)

    try:
        # 询问用户选择
        print("\n📋 请选择生成模式:")
        print("1. 生成50条完整测试数据 (推荐)")
        print("2. 生成5条简单测试数据")
        print("3. 退出程序")

        while True:
            choice = input("\n👉 请输入选择 (1/2/3): ").strip()

            if choice == "1":
                print("\n🚀 您选择了生成50条完整测试数据")
                success_count, failed_count = generate_50_important_matter_records()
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
