"""
武装会议记录本测试数据生成器 - 直接生成版本
参考militia_equipment_inventory生成器模式
"""

import json
import os
import random
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

# 添加项目根目录到Python路径
try:
    project_root = Path(__file__).parent.parent.parent
except NameError:
    project_root = Path.cwd()

sys.path.insert(0, str(project_root))

from app.database import init_database
from app.services.armed_meeting_record_service import armed_meeting_record_service

# 不使用faker，直接使用预定义数据


def generate_armed_meeting_record_data(record_id: int) -> dict:
    """生成单个武装会议记录的完整数据"""

    # 会议名称列表
    meeting_names = [
        "年度军事训练工作会议",
        "民兵整组工作部署会议",
        "国防教育专题会议",
        "武装工作年终总结会议",
        "应急救援演练部署会议",
        "军事训练安全工作会议",
        "征兵工作动员会议",
        "民兵装备管理会议",
        "国防动员工作会议",
        "军民融合发展会议",
        "退役军人工作会议",
        "国防科技工业会议",
        "军政军民团结会议",
        "双拥工作会议",
        "国防建设专题会议",
        "第一季度武装工作例会",
        "第二季度武装工作例会",
        "上半年工作总结会",
        "防汛抗旱应急部署会议",
        "森林防火工作会议",
        "八一建军节座谈会",
        "国庆节安保工作会议",
        "春节拥军优属座谈会",
        "民兵建设发展研讨会",
        "国防法规学习会议",
        "军事技能培训会议",
        "应急救援技能培训会议",
        "国防知识竞赛总结会议",
        "军事理论学习研讨会",
        "民兵干部培训会议",
    ]

    # 会议地点列表
    locations = [
        "县人武部会议室",
        "县政府大会议室",
        "县委常委会议室",
        "军分区作战指挥中心",
        "人武部训练场",
        "县应急指挥中心",
        "武装部办公楼三楼会议室",
        "县级机关大会议厅",
        "军事训练基地会议室",
        "人防办会议室",
        "县委党校大礼堂",
        "县行政中心会议厅",
        "军分区会议室",
        "县政府小会议室",
        "消防大队会议室",
        "公安局会议室",
        "应急管理局会议室",
        "县文化中心会议厅",
        "县体育中心会议室",
        "县图书馆报告厅",
        "县职业技术学校会议室",
        "县宾馆会议厅",
        "镇政府会议室",
        "社区活动中心",
        "村委会会议室",
    ]

    # 参会人员模板
    participants_templates = [
        "县委书记张伟、县长李强、人武部政委王军、人武部部长赵勇等县级领导",
        "军分区司令员刘华、政委陈明、参谋长杨峰、政治工作处主任周涛",
        "各乡镇人武部长、县直相关部门负责人共45人",
        "县四套班子主要领导、人武部全体干部职工共38人",
        "民兵连长李超、指导员马磊、骨干代表等35人",
        "退役军人事务局、应急管理局、教育局等部门负责人25人",
        "各街道办事处主任、社区书记等基层干部42人",
        "县人武部、公安局、消防救援大队负责人及相关工作人员28人",
        "军地双方相关领导和工作人员共52人",
        "县级领导班子成员、人武部机关干部等48人",
        "各民兵营连干部、民兵骨干代表55人",
        "国防教育工作者、学校负责人等32人",
    ]

    # 主持人列表
    hosts = [
        "县委书记张伟",
        "县长李强",
        "人武部政委王军",
        "人武部部长赵勇",
        "军分区参谋长刘华",
        "县委副书记陈明",
        "县政府分管领导杨峰",
        "人武部副部长周涛",
        "军分区政治工作处主任马超",
        "县委常委、人武部政委孙磊",
        "县人大主任朱鹏",
        "县政协主席徐斌",
        "军分区副司令员林辉",
        "县委组织部长黄龙",
        "县委宣传部长曹虎",
    ]

    # 记录人列表
    recorders = [
        "办公室主任刘豹",
        "参谋张鹰",
        "政工干事李狼",
        "办公室秘书王剑",
        "政治工作处干事陈豹",
        "人武部参谋杨虎",
        "办公室副主任周鹰",
        "政工科长吴狼",
        "军务参谋马剑",
        "政治教导员孙豹",
        "机关秘书朱虎",
        "文书档案员徐鹰",
        "信息员林狼",
        "宣传干事黄剑",
        "组织干事曹豹",
    ]

    # 会议内容模板
    content_templates = [
        """<h3>会议基本情况</h3>
<p>根据上级统一部署和工作安排，召开{topic}专题会议，深入学习贯彻相关文件精神，研究部署下一阶段重点工作。</p>

<h3>主要议程</h3>
<ol>
<li>传达学习上级重要会议和文件精神</li>
<li>听取前期{topic}工作情况汇报</li>
<li>分析当前面临的形势和挑战</li>
<li>研究讨论下一步工作措施</li>
<li>明确责任分工和时间要求</li>
</ol>

<h3>会议主要内容</h3>
<p><strong>一、学习传达</strong></p>
<p>会议首先传达了军区、省军区关于{topic}工作的重要指示精神，强调要深入学习领会，结合本地实际抓好贯彻落实。与会人员认真学习了相关文件，进一步统一了思想认识。</p>

<p><strong>二、工作汇报</strong></p>
<p>相关负责同志详细汇报了前期{topic}工作开展情况，总结了取得的成绩，分析了存在的问题和不足，提出了改进建议。</p>

<p><strong>三、形势分析</strong></p>
<p>与会人员围绕当前{topic}工作面临的新形势新任务进行了深入分析，查找薄弱环节，明确努力方向。</p>

<p><strong>四、工作部署</strong></p>
<p>会议对下一阶段{topic}工作进行了全面部署，明确了工作目标、重点任务、责任分工和完成时限。</p>

<h3>会议要求</h3>
<p>1. <strong>提高思想认识</strong>：要充分认识{topic}工作的重要性，增强责任感和使命感。</p>
<p>2. <strong>加强组织领导</strong>：各级要加强对{topic}工作的组织领导，落实工作责任。</p>
<p>3. <strong>强化督导检查</strong>：建立健全督导检查机制，确保各项任务落到实处。</p>
<p>4. <strong>营造良好氛围</strong>：加强宣传教育，营造全社会关心支持{topic}工作的良好氛围。</p>""",
        """<h3>会议纪要</h3>
<p><strong>会议主题：</strong>{topic}工作推进会</p>

<h3>工作报告</h3>
<p><strong>第一部分：工作进展情况</strong></p>
<p>详细汇报了{topic}工作的最新进展，包括：</p>
<ul>
<li>组织体系建设情况：已建立健全各级组织机构</li>
<li>人员队伍状况：现有工作人员专业素质不断提升</li>
<li>设施设备配备：基础设施和装备器材基本满足工作需要</li>
<li>制度建设成果：制定完善了一系列规章制度</li>
</ul>

<p><strong>第二部分：存在困难和问题</strong></p>
<p>客观分析了当前工作中的困难和问题：</p>
<ul>
<li>资金投入不足，影响工作开展</li>
<li>人员力量薄弱，专业人才缺乏</li>
<li>协调机制不够完善，部门配合不够密切</li>
<li>基层基础工作相对薄弱</li>
</ul>

<h3>下步工作安排</h3>
<p><strong>近期重点任务：</strong></p>
<ol>
<li>完善工作方案，细化任务分工</li>
<li>加强人员培训，提升业务能力</li>
<li>改善工作条件，加大保障力度</li>
<li>建立健全制度，规范工作流程</li>
</ol>

<h3>会议总结</h3>
<p>通过此次会议，进一步统一了思想认识，明确了工作方向，理清了工作思路，对推动{topic}工作健康发展具有重要意义。</p>""",
        """<h3>会议记录</h3>
<p><em>会议主题：{topic}工作专题研讨</em></p>

<h3>开场致辞</h3>
<p>主持人首先对与会人员表示欢迎，简要介绍了会议的背景和目的，强调了{topic}工作的重要意义。</p>

<h3>主题发言</h3>
<p><strong>一、当前形势分析</strong></p>
<p>深入分析了{topic}工作面临的新形势新要求，指出了机遇与挑战并存的特点。</p>

<p><strong>二、工作成效总结</strong></p>
<p>全面总结了近期{topic}工作取得的显著成效，肯定了各级各部门的努力和贡献。</p>

<p><strong>三、问题短板梳理</strong></p>
<p>客观梳理了工作中存在的问题和短板，为下步改进提供了方向。</p>

<h3>交流讨论</h3>
<p>与会代表围绕{topic}工作进行了热烈讨论，分享了各自的经验做法，提出了很多建设性意见和建议。</p>

<h3>工作部署</h3>
<p>会议对下一阶段{topic}工作进行了详细部署，明确了目标任务、方法步骤和保障措施。</p>

<h3>总结讲话</h3>
<p>主持人作总结讲话，要求各级要认真贯彻会议精神，扎实推进{topic}工作取得新成效。</p>""",
    ]

    # 会议主题关键词
    topics = [
        "军事训练",
        "民兵整组",
        "国防教育",
        "征兵工作",
        "应急救援",
        "装备管理",
        "国防动员",
        "军民融合",
        "双拥工作",
        "退役军人服务",
        "人民防空",
        "国防科技",
        "军政军民团结",
        "预备役建设",
        "民兵建设",
    ]

    # 生成数据
    meeting_name = random.choice(meeting_names)
    location = random.choice(locations)
    participants = random.choice(participants_templates)
    host = random.choice(hosts)
    recorder = random.choice(recorders)
    topic = random.choice(topics)

    # 生成会议时间（最近2年内的工作时间）
    start_date = datetime.now() - timedelta(days=730)
    random_days = random.randint(0, 730)
    meeting_datetime = start_date + timedelta(days=random_days)

    # 调整为工作时间
    meeting_datetime = meeting_datetime.replace(
        hour=random.choice([9, 10, 14, 15, 16]),
        minute=random.choice([0, 30]),
        second=0,
        microsecond=0,
    )

    # 如果是周末，调整到工作日
    while meeting_datetime.weekday() >= 5:
        meeting_datetime = meeting_datetime + timedelta(days=1)

    # 生成会议内容
    content_template = random.choice(content_templates)
    main_content = content_template.format(topic=topic)

    return {
        "meeting_name": meeting_name,
        "meeting_datetime": meeting_datetime,
        "location": location,
        "participants": participants,
        "host": host,
        "recorder": recorder,
        "main_content": main_content,
    }


def generate_test_data():
    """生成30条武装会议记录测试数据"""
    print("🚀 开始生成30条武装会议记录测试数据...")
    print("=" * 60)

    # 初始化数据库
    print("📊 初始化数据库...")
    init_database()

    success_count = 0
    failed_count = 0

    for i in range(1, 31):
        try:
            print(f"\n🔄 正在生成第 {i} 条数据...")

            # 生成数据
            record_data = generate_armed_meeting_record_data(i)

            # 保存到数据库
            new_record = armed_meeting_record_service.create_record(record_data)
            success_count += 1

            print(f"✅ 成功生成: {new_record.meeting_name}")
            print(
                f"   - 时间: {new_record.meeting_datetime.strftime('%Y-%m-%d %H:%M')}"
            )
            print(f"   - 地点: {new_record.location}")
            print(f"   - 主持人: {new_record.host}")
            print(f"   - ID: {new_record.id}")

            # 每10条显示一次进度
            if i % 10 == 0:
                print(f"📊 进度: {i}/30 (成功: {success_count}, 失败: {failed_count})")

        except Exception as e:
            print(f"❌ 第{i}条数据生成失败: {str(e)}")
            failed_count += 1
            continue

    # 输出最终统计
    print("\n" + "=" * 60)
    print("🎯 数据生成完成!")
    print("=" * 60)
    print(f"📊 总计请求: 30 条")
    print(f"✅ 成功生成: {success_count} 条")
    print(f"❌ 生成失败: {failed_count} 条")
    print(f"📈 成功率: {(success_count/30)*100:.1f}%")

    if success_count > 0:
        print(f"\n🚀 任务完成！成功生成了 {success_count} 条武装会议记录测试数据！")
        print("💡 现在您可以在武装会议记录本页面中查看这些数据了。")
    else:
        print("\n😞 很遗憾，没有成功生成任何数据。")

    return success_count, failed_count


if __name__ == "__main__":
    print("🏛️ 武装会议记录本测试数据生成器")
    print("=" * 60)
    print("💡 本程序将为武装会议记录本系统生成30条测试数据")
    print("🎯 包括：会议名称、时间、地点、参会人员、主持人、记录人、主要内容等")
    print("=" * 60)

    try:
        generate_test_data()
    except Exception as e:
        print(f"\n💥 程序运行时发生错误: {str(e)}")
        import traceback

        traceback.print_exc()
