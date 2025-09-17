"""
武装会议记录本测试数据生成器 - 生成完整测试数据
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
from app.services.armed_meeting_record_service import armed_meeting_record_service

# 初始化Faker，使用中文
fake = Faker("zh_CN")


def generate_armed_meeting_record_data(record_id: int) -> dict:
    """
    生成单个武装会议记录的完整数据
    """
    # 会议名称列表 - 各种类型的武装相关会议
    meeting_names = [
        # 年度重要会议
        "年度军事训练工作会议",
        "年度民兵整组工作会议",
        "年度国防教育工作会议",
        "年度征兵工作总结会议",
        "年度武装工作总结表彰会议",
        "年度双拥工作会议",
        "年度退役军人工作会议",
        # 专项工作会议
        "民兵整组工作部署会议",
        "军事训练安全工作会议",
        "应急救援演练部署会议",
        "民兵装备管理工作会议",
        "国防动员工作会议",
        "军民融合发展会议",
        "国防科技工业会议",
        "军政军民团结会议",
        # 学习培训会议
        "国防教育专题学习会议",
        "军事理论学习研讨会",
        "民兵干部培训会议",
        "国防法规学习会议",
        "军事技能培训会议",
        "应急救援技能培训会议",
        "国防知识竞赛总结会议",
        # 季度例会
        "第一季度武装工作例会",
        "第二季度武装工作例会",
        "第三季度武装工作例会",
        "第四季度武装工作例会",
        "上半年武装工作总结会议",
        "下半年武装工作部署会议",
        # 专题研讨会
        "民兵建设发展研讨会",
        "国防建设专题研讨会",
        "军民融合发展研讨会",
        "应急管理工作研讨会",
        "国防动员能力建设研讨会",
        # 应急会议
        "防汛抗旱应急部署会议",
        "森林防火工作会议",
        "地质灾害防治会议",
        "突发事件应急处置会议",
        "抗震救灾部署会议",
        "疫情防控工作会议",
        # 重要节庆会议
        "八一建军节座谈会",
        "国庆节安保工作会议",
        "春节拥军优属座谈会",
        "清明节烈士纪念活动部署会",
        "五四青年节国防教育会议",
    ]

    # 会议地点列表
    locations = [
        # 政府机关场所
        "县人武部会议室",
        "县政府大会议室",
        "县委常委会议室",
        "县政府小会议室",
        "县委党校大礼堂",
        "县行政中心会议厅",
        "县机关事务管理局会议室",
        # 军事场所
        "军分区作战指挥中心",
        "军分区会议室",
        "人武部训练场",
        "武装部办公楼三楼会议室",
        "军事训练基地会议室",
        "军分区招待所会议厅",
        "预备役训练基地会议室",
        # 应急指挥场所
        "县应急指挥中心",
        "人防办会议室",
        "消防大队会议室",
        "公安局会议室",
        "应急管理局会议室",
        # 其他场所
        "县级机关大会议厅",
        "县委党校阶梯教室",
        "县文化中心会议厅",
        "县体育中心会议室",
        "县图书馆报告厅",
        "县职业技术学校会议室",
        "县宾馆会议厅",
        "镇政府会议室",
        "社区活动中心",
        "村委会会议室",
    ]

    # 参会人员列表模板
    participants_templates = [
        "县委书记{name1}、县长{name2}、人武部政委{name3}、人武部部长{name4}",
        "军分区司令员{name1}、政委{name2}、参谋长{name3}、政治工作处主任{name4}",
        "各乡镇人武部长、县直相关部门负责人共{count}人",
        "县四套班子主要领导、人武部全体干部职工共{count}人",
        "民兵连长{name1}、指导员{name2}、骨干代表等{count}人",
        "退役军人事务局、应急管理局、教育局等部门负责人{count}人",
        "各街道办事处主任、社区书记等基层干部{count}人",
        "县人武部、公安局、消防救援大队负责人及相关工作人员{count}人",
        "军地双方相关领导和工作人员共{count}人",
        "县级领导班子成员、人武部机关干部等{count}人",
        "各民兵营连干部、民兵骨干代表{count}人",
        "国防教育工作者、学校负责人等{count}人",
    ]

    # 主持人列表
    hosts = [
        "县委书记张{suffix}",
        "县长李{suffix}",
        "人武部政委王{suffix}",
        "人武部部长赵{suffix}",
        "军分区参谋长刘{suffix}",
        "县委副书记陈{suffix}",
        "县政府分管领导杨{suffix}",
        "人武部副部长周{suffix}",
        "军分区政治工作处主任吴{suffix}",
        "县委常委、人武部政委马{suffix}",
        "县人大主任孙{suffix}",
        "县政协主席朱{suffix}",
        "军分区副司令员徐{suffix}",
        "县委组织部长林{suffix}",
        "县委宣传部长黄{suffix}",
    ]

    # 记录人列表
    recorders = [
        "办公室主任刘{suffix}",
        "参谋张{suffix}",
        "政工干事李{suffix}",
        "办公室秘书王{suffix}",
        "政治工作处干事陈{suffix}",
        "人武部参谋杨{suffix}",
        "办公室副主任周{suffix}",
        "政工科长吴{suffix}",
        "军务参谋马{suffix}",
        "政治教导员孙{suffix}",
        "机关秘书朱{suffix}",
        "文书档案员徐{suffix}",
        "信息员林{suffix}",
        "宣传干事黄{suffix}",
        "组织干事曹{suffix}",
    ]

    # 常用姓氏后缀
    name_suffixes = [
        "伟",
        "强",
        "明",
        "华",
        "军",
        "勇",
        "杰",
        "峰",
        "涛",
        "超",
        "磊",
        "鹏",
        "斌",
        "辉",
        "龙",
        "虎",
        "豹",
        "鹰",
        "狼",
        "剑",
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
<p><strong>时间：</strong>{date_str}</p>
<p><strong>主题：</strong>{topic}工作专题会议</p>

<h3>会议背景</h3>
<p>为深入贯彻落实上级关于{topic}工作的决策部署，结合当前工作实际，特召开此次专题会议，研究解决存在问题，推动工作取得新突破。</p>

<h3>讨论议题</h3>
<h4>（一）工作回顾</h4>
<p>总结了近期{topic}工作取得的主要成绩：</p>
<ul>
<li>组织架构进一步完善，工作机制不断健全</li>
<li>各项制度建设取得新进展，规范化水平明显提升</li>
<li>队伍建设得到加强，整体素质有所提高</li>
<li>基础设施建设稳步推进，保障能力逐步增强</li>
</ul>

<h4>（二）问题分析</h4>
<p>深入分析了当前{topic}工作中存在的主要问题：</p>
<ul>
<li>思想认识有待进一步提高，重视程度还需加强</li>
<li>工作力度需要加大，推进速度有待提升</li>
<li>协调配合机制需要完善，合力作用发挥不够</li>
<li>基础保障还需加强，条件建设滞后</li>
</ul>

<h4>（三）对策措施</h4>
<p>针对存在问题，制定了具体的改进措施：</p>
<ol>
<li>加强学习教育，提高思想认识水平</li>
<li>完善工作机制，形成推进合力</li>
<li>加大投入力度，改善保障条件</li>
<li>强化督导检查，确保工作落实</li>
</ol>

<h3>会议决定</h3>
<p>经过充分讨论，会议形成以下决定：</p>
<p>1. 成立{topic}工作领导小组，统筹推进各项工作</p>
<p>2. 制定详细的工作计划，明确时间节点和责任人</p>
<p>3. 建立定期督查通报机制，跟踪工作进展情况</p>
<p>4. 加强宣传引导，营造良好的工作氛围</p>""",
        """<h3>会议记录</h3>
<p><em>会议主题：{topic}工作推进会</em></p>

<h3>开场致辞</h3>
<p>主持人首先对与会人员表示欢迎，简要介绍了会议的背景和目的，强调了{topic}工作的重要意义。</p>

<h3>工作报告</h3>
<p><strong>第一部分：工作进展情况</strong></p>
<p>详细汇报了{topic}工作的最新进展，包括：</p>
<ul>
<li>组织体系建设情况：已建立健全各级组织机构</li>
<li>人员队伍状况：现有工作人员{count}人，专业素质不断提升</li>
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

<h3>交流发言</h3>
<p>与会代表围绕{topic}工作进行了热烈讨论，分享了各自的经验做法，提出了很多建设性意见和建议。</p>

<h3>下步工作安排</h3>
<p><strong>近期重点任务：</strong></p>
<ol>
<li>完善工作方案，细化任务分工</li>
<li>加强人员培训，提升业务能力</li>
<li>改善工作条件，加大保障力度</li>
<li>建立健全制度，规范工作流程</li>
</ol>

<p><strong>长远发展目标：</strong></p>
<p>努力建设一支政治过硬、素质优良、作风严谨、保障有力的{topic}工作队伍，为维护国家安全和社会稳定提供坚强保障。</p>

<h3>会议总结</h3>
<p>通过此次会议，进一步统一了思想认识，明确了工作方向，理清了工作思路，对推动{topic}工作健康发展具有重要意义。</p>""",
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
        "国防后备力量",
        "军事斗争准备",
        "国防法制",
        "军事理论",
        "战备训练",
    ]

    # 生成基本数据
    meeting_name = random.choice(meeting_names)
    location = random.choice(locations)
    topic = random.choice(topics)

    # 生成随机姓名
    suffix = random.choice(name_suffixes)
    host = random.choice(hosts).format(suffix=suffix)
    recorder = random.choice(recorders).format(suffix=suffix)

    # 生成参会人员
    participants_template = random.choice(participants_templates)
    if "{name1}" in participants_template:
        names = [fake.last_name() + random.choice(name_suffixes) for _ in range(4)]
        participants = participants_template.format(
            name1=names[0], name2=names[1], name3=names[2], name4=names[3]
        )
    elif "{count}" in participants_template:
        count = random.randint(15, 80)
        participants = participants_template.format(count=count)
    else:
        participants = participants_template

    # 生成会议时间（最近2年内的工作时间）
    meeting_datetime = fake.date_time_between(start_date="-2y", end_date="now")
    # 调整为工作时间
    meeting_datetime = meeting_datetime.replace(
        hour=random.choice([9, 10, 14, 15, 16]),
        minute=random.choice([0, 30]),
        second=0,
        microsecond=0,
    )

    # 如果是周末，调整到工作日
    while meeting_datetime.weekday() >= 5:  # 0-6，5和6是周末
        meeting_datetime = meeting_datetime + timedelta(days=1)

    # 生成会议内容
    content_template = random.choice(content_templates)
    main_content = content_template.format(
        topic=topic,
        date_str=meeting_datetime.strftime("%Y年%m月%d日"),
        count=random.randint(20, 100),
    )

    # 返回完整数据
    return {
        "meeting_name": meeting_name,
        "meeting_datetime": meeting_datetime,
        "location": location,
        "participants": participants,
        "host": host,
        "recorder": recorder,
        "main_content": main_content,
    }


def generate_50_armed_meeting_records():
    """
    生成50条武装会议记录测试数据
    """
    print("🚀 开始生成50条武装会议记录测试数据...")
    print("=" * 60)

    # 初始化数据库
    print("📊 初始化数据库...")
    init_database()

    # 生成数据统计
    success_count = 0
    failed_count = 0
    generated_records = []

    for i in range(1, 51):
        try:
            print(f"\n🔄 正在生成第 {i} 条数据...")

            # 生成武装会议记录数据
            record_data = generate_armed_meeting_record_data(i)

            # 保存到数据库
            new_record = armed_meeting_record_service.create_record(record_data)

            # 记录成功信息
            generated_records.append(
                {
                    "id": new_record.id,
                    "serial_number": new_record.serial_number,
                    "meeting_name": new_record.meeting_name,
                    "meeting_datetime": (
                        record_data.get("meeting_datetime").isoformat()
                        if record_data.get("meeting_datetime")
                        else None
                    ),
                    "location": new_record.location,
                    "host": new_record.host,
                    "recorder": new_record.recorder,
                }
            )

            success_count += 1
            print(
                f"✅ 成功生成: {new_record.meeting_name} - {new_record.meeting_datetime.strftime('%Y-%m-%d %H:%M')} - {new_record.location} - 主持人: {new_record.host} - ID: {new_record.id}"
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
    report_path = project_root / "armed_meeting_record_generation_report.json"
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
        location_stats = {}
        host_stats = {}

        for record in generated_records:
            location = record["location"]
            host = record["host"]

            location_stats[location] = location_stats.get(location, 0) + 1
            host_stats[host] = host_stats.get(host, 0) + 1

        print(f"\n📋 数据分析:")
        print(f"   🏢 会议地点数量: {len(location_stats)} 个")
        print(f"   👤 主持人数量: {len(host_stats)} 人")

        # 显示前5个会议地点
        top_locations = sorted(
            location_stats.items(), key=lambda x: x[1], reverse=True
        )[:5]
        print(f"   📊 主要会议地点:")
        for location, count in top_locations:
            print(f"      - {location}: {count} 次")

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
            "meeting_name": "年度军事训练工作会议",
            "meeting_datetime": datetime.now() - timedelta(days=30),
            "location": "县人武部会议室",
            "participants": "县委书记张三、县长李四、人武部政委王五、人武部部长赵六等",
            "host": "县委书记张三",
            "recorder": "办公室主任刘七",
            "main_content": """<h3>会议议程</h3>
<p>1. 传达上级军事训练工作指示</p>
<p>2. 总结年度训练工作情况</p>
<p>3. 部署下年度训练计划</p>

<h3>主要内容</h3>
<p><strong>一、工作总结</strong></p>
<p>今年以来，各级认真贯彻军事训练工作要求，训练质量稳步提升，圆满完成各项训练任务。</p>

<p><strong>二、下步工作</strong></p>
<p>要继续加强军事训练工作，提升训练水平，确保部队战斗力不断增强。</p>""",
        },
        {
            "meeting_name": "民兵整组工作部署会议",
            "meeting_datetime": datetime.now() - timedelta(days=60),
            "location": "县政府大会议室",
            "participants": "各乡镇人武部长、县直相关部门负责人共35人",
            "host": "县长李四",
            "recorder": "参谋张八",
            "main_content": """<h3>会议主题</h3>
<p>部署新一轮民兵整组工作，确保按时完成整组任务。</p>

<h3>工作要求</h3>
<p>1. 严格按照标准要求开展整组工作</p>
<p>2. 确保人员数量和质量双达标</p>
<p>3. 加强组织领导，落实工作责任</p>""",
        },
        {
            "meeting_name": "国防教育专题会议",
            "meeting_datetime": datetime.now() - timedelta(days=90),
            "location": "县委党校大礼堂",
            "participants": "国防教育工作者、学校负责人等45人",
            "host": "县委宣传部长",
            "recorder": "政工干事李九",
            "main_content": """<h3>教育主题</h3>
<p>深入开展全民国防教育，增强国防意识。</p>

<h3>主要措施</h3>
<p>1. 加强学校国防教育</p>
<p>2. 开展全民国防教育活动</p>
<p>3. 创新教育方式方法</p>""",
        },
        {
            "meeting_name": "应急救援演练部署会议",
            "meeting_datetime": datetime.now() - timedelta(days=120),
            "location": "县应急指挥中心",
            "participants": "县人武部、公安局、消防救援大队负责人及相关工作人员25人",
            "host": "县政府分管领导",
            "recorder": "办公室秘书王十",
            "main_content": """<h3>演练目的</h3>
<p>检验应急救援能力，提升协同作战水平。</p>

<h3>演练安排</h3>
<p>1. 制定详细演练方案</p>
<p>2. 明确各部门职责分工</p>
<p>3. 做好安全保障工作</p>""",
        },
        {
            "meeting_name": "双拥工作年度总结会议",
            "meeting_datetime": datetime.now() - timedelta(days=150),
            "location": "县级机关大会议厅",
            "participants": "军地双方相关领导和工作人员共60人",
            "host": "县委副书记",
            "recorder": "政治工作处干事",
            "main_content": """<h3>工作成果</h3>
<p>一年来，双拥工作取得显著成效，军政军民团结更加巩固。</p>

<h3>表彰先进</h3>
<p>对在双拥工作中表现突出的单位和个人进行表彰。</p>

<h3>下步计划</h3>
<p>继续深化双拥工作，推动军民融合深度发展。</p>""",
        },
    ]

    success_count = 0
    failed_count = 0

    for i, data in enumerate(simple_data, 1):
        try:
            print(f"\n🔄 正在生成第 {i} 条数据: {data['meeting_name']}...")

            # 保存到数据库
            new_record = armed_meeting_record_service.create_record(data)
            success_count += 1

            print(
                f"✅ 成功生成: {new_record.meeting_name} - {new_record.location} - {new_record.host}"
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
    print("🏛️ 武装会议记录本测试数据生成器")
    print("=" * 60)
    print("💡 本程序将为武装会议记录本系统生成测试数据")
    print("🎯 生成数据包括：会议名称、时间、地点、参会人员、主持人、记录人、主要内容等")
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
                success_count, failed_count = generate_50_armed_meeting_records()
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
            print(f"\n🚀 任务完成！成功生成了 {success_count} 条武装会议记录测试数据！")
            print("💡 现在您可以在武装会议记录本页面中查看这些数据了。")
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
