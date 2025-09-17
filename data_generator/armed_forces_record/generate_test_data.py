"""
武装要事记录本测试数据生成器 - 生成80条测试数据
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
from app.services.armed_forces_record_service import armed_forces_record_service

# 初始化Faker，使用中文
fake = Faker("zh_CN")


def generate_armed_forces_record_data(record_id: int) -> dict:
    """
    生成单个武装要事记录的完整数据
    """
    # 要事名称列表 - 民兵武装要事常见类型
    event_names = [
        # 训练类要事
        "民兵应急分队拉动训练",
        "民兵军事训练考核",
        "民兵实弹射击训练",
        "民兵战术演练",
        "民兵应急处突演练",
        "民兵联合训练演习",
        "民兵装备操作训练",
        "民兵体能考核训练",
        "民兵技能比武",
        "民兵专业训练",
        # 任务执行类
        "抗洪抢险救援任务",
        "森林火灾扑救",
        "地震救援行动",
        "台风应急处置",
        "山洪泥石流救援",
        "城市内涝排险",
        "重大活动安保",
        "维稳处突任务",
        "反恐演练",
        "边防巡逻任务",
        # 装备管理类
        "武器装备检查",
        "装备器材保养",
        "弹药清点核查",
        "装备入库登记",
        "装备报废处置",
        "新装备接收",
        "装备技术检修",
        "装备安全检查",
        "装备调拨转移",
        "装备质量检验",
        # 组织建设类
        "民兵组织整顿",
        "民兵编制调整",
        "民兵干部培训",
        "民兵政治教育",
        "民兵入队仪式",
        "民兵表彰大会",
        "民兵退役仪式",
        "民兵思想教育",
        "民兵纪律教育",
        "民兵作风整顿",
        # 后勤保障类
        "民兵野战给养保障",
        "民兵医疗救护",
        "民兵运输保障",
        "民兵通信保障",
        "民兵工程保障",
        "民兵装备维修",
        "民兵生活保障",
        "民兵安全保障",
        "民兵技术保障",
        "民兵后勤演练",
        # 协调配合类
        "军地联合演练",
        "警民联合行动",
        "军警民联防",
        "应急联动演练",
        "跨区域协作",
        "部门协调会议",
        "联合指挥演练",
        "信息共享交流",
        "技术合作交流",
        "经验交流会",
        # 特殊任务类
        "重大节庆安保",
        "重要会议保障",
        "重点目标守卫",
        "边境管控任务",
        "海上搜救",
        "空中搜救",
        "核生化防护",
        "网络安全防护",
        "信息安全保密",
        "反间谍斗争",
    ]

    # 发生地点列表
    locations = [
        # 训练基地
        "县民兵训练基地",
        "市军事训练中心",
        "省军区训练场",
        "野战训练基地",
        "靶场训练区",
        "战术训练场",
        "综合训练基地",
        "专业训练中心",
        "应急训练基地",
        "模拟训练场",
        # 自然地理位置
        f"{fake.city()}市区",
        f"{fake.city()}县城",
        f"{fake.district()}乡镇",
        f"{fake.district()}村庄",
        f"{fake.city()}工业园区",
        f"{fake.city()}开发区",
        f"{fake.city()}新区",
        f"{fake.city()}港口",
        f"{fake.city()}机场",
        f"{fake.city()}车站",
        # 重要设施
        "重要军事设施",
        "关键基础设施",
        "重点保护目标",
        "政府机关大院",
        "重要会议场所",
        "大型活动现场",
        "交通枢纽",
        "能源设施",
        "通信设施",
        "水利设施",
        # 灾害现场
        "洪涝灾害现场",
        "地质灾害现场",
        "火灾现场",
        "事故现场",
        "危险化学品泄漏现场",
        "建筑物倒塌现场",
        "道路塌陷现场",
        "桥梁损毁现场",
        "供水中断现场",
        "电力中断现场",
    ]

    # 参与人员模板
    personnel_templates = [
        # 按单位分类
        "县人武部全体官兵",
        "市人武部机关干部",
        "省军区指导组",
        "武警支队官兵",
        "公安局特警队",
        "消防救援队伍",
        "医疗救护队",
        "工程抢险队",
        "通信保障队",
        "后勤保障队",
        # 按专业分类
        "应急救援分队",
        "防化分队",
        "工兵分队",
        "通信分队",
        "卫生分队",
        "运输分队",
        "侦察分队",
        "警戒分队",
        "炮兵分队",
        "装甲分队",
        # 按规模分类
        "基干民兵连队",
        "普通民兵分队",
        "专业技术民兵",
        "预备役部队",
        "志愿者队伍",
        "专家技术组",
        "指挥协调组",
        "现场作业组",
        "安全警戒组",
        "后勤保障组",
    ]

    # 动用装备列表
    equipment_templates = [
        # 武器装备
        "自动步枪、手枪、防弹衣、钢盔",
        "冲锋枪、狙击步枪、夜视仪、对讲机",
        "轻机枪、榴弹发射器、望远镜、GPS定位仪",
        "重机枪、迫击炮、激光测距仪、战术背心",
        "反坦克火箭筒、地雷探测器、防毒面具",
        # 车辆装备
        "军用卡车、越野车、装甲车、工程车",
        "救护车、消防车、通信车、指挥车",
        "运输车、油料车、维修车、炊事车",
        "吊车、推土机、挖掘机、清障车",
        "橡皮艇、冲锋舟、救生艇、登陆艇",
        # 通信器材
        "短波电台、超短波电台、卫星电话、对讲机",
        "移动通信基站、野战光缆、信号弹、信号旗",
        "计算机设备、服务器、网络设备、视频会议系统",
        "监控摄像头、无人机、雷达设备、电子干扰器",
        "GPS导航、北斗终端、地图测绘仪、气象仪器",
        # 医疗器材
        "野战医疗包、担架、氧气瓶、除颤仪",
        "手术器械、输液设备、血压计、体温计",
        "药品药物、医用敷料、消毒用品、防护用品",
        "救护设备、监护仪器、检验设备、X光机",
        "救生器材、急救药品、医疗帐篷、手术灯",
        # 工程器材
        "铁锹、镐头、锤子、撬棍、绳索",
        "电锯、切割机、焊接设备、起重设备",
        "发电机、照明设备、水泵、抽水机",
        "帐篷、野营装备、炊事用具、净水设备",
        "防水材料、加固材料、修复材料、标识用品",
    ]

    # 简要经过模板
    brief_process_templates = [
        # 训练类
        """<h3>训练准备阶段</h3>
<p>接到上级训练指示后，立即组织人员集结，检查装备器材，制定训练计划。参训人员按时到位，装备检查完毕，训练场地准备就绪。</p>
<h3>训练实施阶段</h3>
<p>按照训练计划，依次开展理论学习、技能训练、实战演练等科目。重点加强战术动作、协同配合、应急处置等能力训练。</p>
<h3>训练总结阶段</h3>
<p>训练结束后，及时进行总结讲评，分析训练效果，查找存在问题，提出改进措施。全体参训人员表现良好，达到预期训练目标。</p>""",
        """<h3>任务部署</h3>
<p>接到应急处突任务后，立即启动应急预案，组织相关人员紧急集结。明确任务分工，下达行动指令，确保快速响应。</p>
<h3>现场处置</h3>
<p>到达现场后，迅速了解情况，设立指挥部，划定警戒区域。按照预案要求，有序开展各项处置工作，确保现场安全稳定。</p>
<h3>任务完成</h3>
<p>经过全体参战人员共同努力，圆满完成各项任务。现场秩序良好，无人员伤亡，达到预期效果。</p>""",
        """<h3>前期准备</h3>
<p>根据上级指示精神，认真组织筹备工作。制定详细方案，明确责任分工，落实保障措施，确保各项工作有序推进。</p>
<h3>组织实施</h3>
<p>严格按照既定方案执行，加强组织协调，注重过程管控，及时解决遇到的问题。参与人员积极配合，工作进展顺利。</p>
<h3>效果评估</h3>
<p>活动结束后，认真总结经验教训，客观评估工作效果。整体来看，组织有力，执行到位，效果良好，达到预期目标。</p>""",
        """<h3>情况通报</h3>
<p>接到紧急通知，某地发生突发事件，需要立即组织力量进行处置。立即启动应急机制，组织相关人员和装备快速集结。</p>
<h3>快速响应</h3>
<p>在规定时间内完成集结，装备检查完毕，人员状态良好。按照指挥部指令，迅速赶赴事发现场，做好应急处置准备。</p>
<h3>现场作业</h3>
<p>到达现场后，立即展开各项工作。设立临时指挥所，建立通信联络，组织现场警戒。按照分工有序开展救援、疏散、保障等工作。</p>
<h3>任务总结</h3>
<p>经过持续作业，成功完成各项任务。现场局势得到有效控制，人员财产安全得到保障，充分体现了应急队伍的战斗力。</p>""",
    ]

    # 生成基本信息
    name = random.choice(event_names)
    location = random.choice(locations)

    # 生成发生时间（最近2年内的随机时间）
    occurrence_time = fake.date_time_between(start_date="-2y", end_date="now")

    # 生成参与人员信息
    personnel_base = random.choice(personnel_templates)
    personnel_count = random.randint(10, 200)
    personnel = f"{personnel_base}，共计{personnel_count}人"

    # 30%概率添加详细人员信息
    if random.random() < 0.3:
        additional_info = [
            f"指挥员：{fake.name()}",
            f"参谋人员：{random.randint(2, 8)}人",
            f"技术人员：{random.randint(5, 15)}人",
            f"保障人员：{random.randint(8, 25)}人",
        ]
        personnel += f"。具体组成：{', '.join(additional_info)}"

    # 生成动用装备（70%概率有装备）
    equipment_used = None
    if random.random() < 0.7:
        equipment_used = random.choice(equipment_templates)

    # 生成星期几
    weekdays = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]
    day_of_week = weekdays[occurrence_time.weekday()]

    # 生成天气
    weather_options = [
        "晴",
        "多云",
        "阴",
        "小雨",
        "中雨",
        "大雨",
        "暴雨",
        "雷阵雨",
        "小雪",
        "中雪",
        "大雪",
        "雾",
        "霾",
        "沙尘",
    ]
    weather = random.choice(weather_options)

    # 生成记录人
    recorder_names = [
        "张军",
        "李强",
        "王伟",
        "刘杰",
        "陈明",
        "杨勇",
        "赵磊",
        "周涛",
        "吴峰",
        "郑华",
        "孙亮",
        "朱鹏",
        "徐刚",
        "何龙",
        "林虎",
        "黄豹",
        "马超",
        "高飞",
        "卢健",
        "蒋锋",
        "任刚",
        "石磊",
        "贾勇",
        "秦强",
        "邓辉",
        "蔡军",
        "田伟",
        "白杰",
        "关明",
        "包峰",
        "左强",
        "史军",
    ]
    recorder = random.choice(recorder_names)

    # 生成简要经过
    brief_process = random.choice(brief_process_templates)

    # 根据要事类型添加特定内容
    if "训练" in name:
        brief_process = brief_process_templates[0]
    elif "救援" in name or "抢险" in name:
        brief_process = brief_process_templates[1]
    elif "演练" in name or "演习" in name:
        brief_process = brief_process_templates[1]
    else:
        brief_process = random.choice(brief_process_templates)

    # 返回完整数据
    return {
        "serial_number": record_id,
        "name": name,
        "occurrence_time": occurrence_time,
        "day_of_week": day_of_week,
        "weather": weather,
        "recorder": recorder,
        "location": location,
        "personnel": personnel,
        "equipment_used": equipment_used,
        "brief_process": brief_process,
        "attachments": "[]",  # 空附件列表
    }


def generate_80_armed_forces_records():
    """
    生成80条武装要事记录本测试数据
    """
    print("🚀 开始生成80条武装要事记录本测试数据...")
    print("=" * 60)

    # 初始化数据库
    print("📊 初始化数据库...")
    init_database()

    # 生成数据统计
    success_count = 0
    failed_count = 0
    generated_records = []

    for i in range(1, 81):
        try:
            print(f"\n🔄 正在生成第 {i} 条数据...")

            # 生成武装要事记录数据
            record_data = generate_armed_forces_record_data(i)

            # 保存到数据库
            new_record = armed_forces_record_service.create_record(record_data)

            # 记录成功信息
            generated_records.append(
                {
                    "id": new_record.id,
                    "serial_number": new_record.serial_number,
                    "name": new_record.name,
                    "occurrence_time": (
                        record_data.get("occurrence_time").isoformat()
                        if record_data.get("occurrence_time")
                        else None
                    ),
                    "location": new_record.location,
                    "personnel": (
                        new_record.personnel[:50] + "..."
                        if len(new_record.personnel) > 50
                        else new_record.personnel
                    ),
                    "equipment_used": (
                        new_record.equipment_used[:30] + "..."
                        if new_record.equipment_used
                        and len(new_record.equipment_used) > 30
                        else new_record.equipment_used
                    ),
                }
            )

            success_count += 1
            print(
                f"✅ 成功生成: {new_record.name} - {new_record.location} - 参与人员:{new_record.personnel[:20]}... - ID: {new_record.id}"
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
        "generated_records": generated_records,
    }

    # 保存报告
    report_path = project_root / "armed_forces_record_generation_report.json"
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
        location_stats = {}
        event_type_stats = {}

        for record in generated_records:
            location = record["location"]
            name = record["name"]

            location_stats[location] = location_stats.get(location, 0) + 1

            # 简单的事件类型统计
            if "训练" in name:
                event_type = "训练类"
            elif "救援" in name or "抢险" in name:
                event_type = "救援类"
            elif "演练" in name or "演习" in name:
                event_type = "演练类"
            elif "检查" in name or "核查" in name:
                event_type = "检查类"
            elif "保障" in name:
                event_type = "保障类"
            else:
                event_type = "其他类"

            event_type_stats[event_type] = event_type_stats.get(event_type, 0) + 1

        print(f"\n📋 数据分析:")
        print(f"   📍 涉及地点数量: {len(location_stats)} 个")
        print(f"   📊 事件类型数量: {len(event_type_stats)} 种")

        # 显示前5个地点
        top_locations = sorted(
            location_stats.items(), key=lambda x: x[1], reverse=True
        )[:5]
        print(f"   🏢 主要发生地点:")
        for location, count in top_locations:
            print(f"      - {location}: {count} 次")

        # 显示事件类型分布
        print(f"   📈 事件类型分布:")
        for event_type, count in sorted(
            event_type_stats.items(), key=lambda x: x[1], reverse=True
        ):
            print(f"      - {event_type}: {count} 次")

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
            "name": "民兵应急分队拉动训练",
            "occurrence_time": datetime.now() - timedelta(days=30),
            "day_of_week": "星期三",
            "weather": "晴",
            "recorder": "张军",
            "location": "县民兵训练基地",
            "personnel": "县人武部全体官兵、基干民兵连队，共计80人",
            "equipment_used": "自动步枪、防弹衣、对讲机、军用卡车",
            "brief_process": """<h3>训练准备阶段</h3>
<p>接到上级训练指示后，立即组织人员集结，检查装备器材，制定训练计划。参训人员按时到位，装备检查完毕，训练场地准备就绪。</p>
<h3>训练实施阶段</h3>
<p>按照训练计划，依次开展理论学习、技能训练、实战演练等科目。重点加强战术动作、协同配合、应急处置等能力训练。</p>
<h3>训练总结阶段</h3>
<p>训练结束后，及时进行总结讲评，分析训练效果，查找存在问题，提出改进措施。全体参训人员表现良好，达到预期训练目标。</p>""",
            "attachments": "[]",
        },
        {
            "serial_number": 2,
            "name": "抗洪抢险救援任务",
            "occurrence_time": datetime.now() - timedelta(days=60),
            "day_of_week": "星期二",
            "weather": "大雨",
            "recorder": "李强",
            "location": "县城河堤段",
            "personnel": "应急救援分队、工兵分队、医疗救护队，共计120人",
            "equipment_used": "橡皮艇、救生设备、抽水机、照明设备、医疗器材",
            "brief_process": """<h3>紧急集结</h3>
<p>接到抗洪抢险命令后，立即启动应急预案，组织相关人员和装备紧急集结。在规定时间内完成集结，迅速赶赴抗洪一线。</p>
<h3>现场救援</h3>
<p>到达现场后，立即展开救援工作。设立临时指挥所，组织人员疏散，抢修受损设施，确保人民群众生命财产安全。</p>
<h3>任务完成</h3>
<p>经过连续奋战，成功控制险情，无人员伤亡。充分体现了民兵队伍能打胜仗的过硬作风。</p>""",
            "attachments": "[]",
        },
        {
            "serial_number": 3,
            "name": "武器装备检查",
            "occurrence_time": datetime.now() - timedelta(days=90),
            "day_of_week": "星期五",
            "weather": "多云",
            "recorder": "王伟",
            "occurrence_time": datetime.now() - timedelta(days=90),
            "day_of_week": "星期五",
            "weather": "多云",
            "recorder": "王伟",
            "location": "县人武部装备库",
            "personnel": "装备管理人员、技术检验人员，共计15人",
            "equipment_used": "检测仪器、维修工具、清洁用品",
            "brief_process": """<h3>检查准备</h3>
<p>制定详细的检查计划，明确检查标准和要求。组织专业技术人员，准备检测设备和工具。</p>
<h3>全面检查</h3>
<p>对库存武器装备进行逐一检查，重点检查性能状态、保管条件、账目记录等。发现问题及时处理。</p>
<h3>整改完善</h3>
<p>针对检查中发现的问题，制定整改措施，限期完成整改。确保武器装备始终处于良好状态。</p>""",
            "attachments": "[]",
        },
        {
            "serial_number": 4,
            "name": "重大活动安保",
            "occurrence_time": datetime.now() - timedelta(days=120),
            "day_of_week": "星期六",
            "weather": "阴",
            "recorder": "刘杰",
            "location": "市政府会议中心",
            "personnel": "安保分队、警戒分队、后勤保障组，共计60人",
            "equipment_used": "通信设备、监控器材、安检设备、警戒器材",
            "brief_process": """<h3>安保部署</h3>
<p>根据安保要求，制定详细安保方案，明确责任分工。提前进行现场勘察，部署安保力量。</p>
<h3>现场执勤</h3>
<p>严格按照安保方案执行，加强现场警戒，维护会场秩序。确保活动安全顺利进行。</p>
<h3>圆满完成</h3>
<p>活动期间秩序良好，无安全事故发生。圆满完成安保任务，得到上级肯定。</p>""",
            "attachments": "[]",
        },
        {
            "serial_number": 5,
            "name": "民兵政治教育",
            "occurrence_time": datetime.now() - timedelta(days=150),
            "day_of_week": "星期一",
            "weather": "晴",
            "recorder": "陈明",
            "location": "县人武部会议室",
            "personnel": "全县基干民兵骨干，共计50人",
            "equipment_used": "多媒体设备、学习资料、宣传展板",
            "brief_process": """<h3>教育准备</h3>
<p>精心制定教育计划，准备教育内容和资料。邀请专家学者授课，确保教育质量。</p>
<h3>组织学习</h3>
<p>采取专题授课、讨论交流、观看视频等多种形式，增强教育的针对性和实效性。</p>
<h3>巩固成果</h3>
<p>通过考试测评、心得交流等方式，检验教育效果。参训人员思想觉悟和政治素质得到明显提升。</p>""",
            "attachments": "[]",
        },
    ]

    success_count = 0
    failed_count = 0

    for i, data in enumerate(simple_data, 1):
        try:
            print(f"\n🔄 正在生成第 {i} 条数据: {data['name']}...")

            # 保存到数据库
            new_record = armed_forces_record_service.create_record(data)
            success_count += 1

            print(
                f"✅ 成功生成: {new_record.name} - {new_record.location} - ID: {new_record.id}"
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
    print("🏛️ 武装要事记录本测试数据生成器")
    print("=" * 60)
    print("💡 本程序将为武装要事记录本系统生成测试数据")
    print("🎯 生成数据包括：序号、名称、发生时间、地点、人员、动用装备、简要经过等")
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
                success_count, failed_count = generate_80_armed_forces_records()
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
                f"\n🚀 任务完成！成功生成了 {success_count} 条武装要事记录本测试数据！"
            )
            print("💡 现在您可以在武装要事记录本页面中查看这些数据了。")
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
