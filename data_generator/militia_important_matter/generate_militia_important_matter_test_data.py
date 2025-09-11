"""
民兵要事登记本测试数据生成器
"""

import json
import random
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

from faker import Faker

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from app.database import DatabaseManager
from app.models.militia_important_matter import MilitiaImportantMatter

# 创建Faker实例
fake = Faker("zh_CN")

# 创建数据库管理器
db_manager = DatabaseManager()


def generate_test_data():
    """生成测试数据"""
    session = db_manager.SessionLocal()

    # 单位选项
    units = [
        "城关镇民兵连",
        "新华街道民兵营",
        "开发区民兵连",
        "东城街道民兵连",
        "西城街道民兵连",
        "南郊镇民兵连",
        "北郊镇民兵连",
        "工业园区民兵连",
        "高新区民兵连",
        "农业合作社民兵班",
        "建筑公司民兵班",
        "运输公司民兵班",
        "商贸中心民兵班",
        "市场管理民兵班",
        "物业公司民兵班",
        "安保公司民兵班",
        "医院民兵班",
        "学校民兵班",
        "银行民兵班",
        "电力公司民兵班",
    ]

    # 事件类型选项
    events = [
        "民兵军事训练",
        "应急救援演练",
        "国防教育讲座",
        "政治理论学习",
        "军事技能考核",
        "防汛抗洪准备",
        "森林防火巡逻",
        "维稳安保任务",
        "抢险救灾行动",
        "军民联谊活动",
        "装备保养维护",
        "战备值班检查",
        "民兵整组工作",
        "军事理论考试",
        "实弹射击训练",
        "野外拉练活动",
        "通信保障演练",
        "医疗救护训练",
        "交通疏导演练",
        "反恐维稳演习",
        "网络安全培训",
        "法制教育学习",
        "思想政治教育",
        "军民融合座谈",
        "双拥工作会议",
        "征兵宣传活动",
        "退役军人座谈",
        "爱国主义教育",
        "革命传统教育",
        "党史学习教育",
    ]

    # 天气选项
    weather_options = [
        "晴天",
        "多云",
        "阴天",
        "小雨",
        "中雨",
        "大雨",
        "雷阵雨",
        "雾天",
        "风天",
        "雪天",
        "霜天",
        "冰雹",
    ]

    # 值班员（干部）选项
    duty_officers = [
        "张连长",
        "李排长",
        "王班长",
        "陈参谋",
        "刘干事",
        "赵指导员",
        "孙副连长",
        "周军事主官",
        "吴政工干部",
        "郑作训参谋",
        "冯后勤干部",
        "褚通信员",
        "卫卫生员",
        "蒋技术员",
        "韩驾驶员",
        "杨炊事员",
        "朱修理员",
        "秦保管员",
        "尤文书",
        "许司号员",
    ]

    # 领导签字选项
    leaders = [
        "军分区司令员",
        "人武部部长",
        "人武部政委",
        "镇党委书记",
        "镇长",
        "武装部长",
        "分管副镇长",
        "党委副书记",
        "人大主席",
        "政协主席",
        "纪委书记",
        "组织委员",
        "宣传委员",
        "统战委员",
        "政法委员",
    ]

    # 动态安排内容模板
    schedule_templates = {
        "morning": [
            {"time": "06:30-07:00", "activity": "起床整理内务"},
            {"time": "07:00-07:30", "activity": "早操体能训练"},
            {"time": "07:30-08:30", "activity": "早餐及个人卫生"},
            {"time": "08:30-09:00", "activity": "集合点名"},
            {"time": "09:00-10:30", "activity": "军事理论学习"},
            {"time": "10:30-11:00", "activity": "课间休息"},
            {"time": "11:00-12:00", "activity": "队列训练"},
            {"time": "08:00-09:30", "activity": "政治学习"},
            {"time": "09:30-10:00", "activity": "课间讨论"},
            {"time": "10:00-11:30", "activity": "专业技能训练"},
            {"time": "11:30-12:00", "activity": "训练总结"},
        ],
        "afternoon": [
            {"time": "14:00-14:30", "activity": "集合整队"},
            {"time": "14:30-15:30", "activity": "武器装备检查"},
            {"time": "15:30-16:00", "activity": "课间休息"},
            {"time": "16:00-17:30", "activity": "实弹射击训练"},
            {"time": "17:30-18:00", "activity": "装备收整"},
            {"time": "14:00-15:30", "activity": "战术训练"},
            {"time": "15:30-16:00", "activity": "休息调整"},
            {"time": "16:00-17:00", "activity": "体能测试"},
            {"time": "17:00-17:30", "activity": "成绩统计"},
            {"time": "14:30-16:00", "activity": "应急演练"},
            {"time": "16:00-17:30", "activity": "演练总结"},
        ],
        "evening": [
            {"time": "19:00-19:30", "activity": "晚点名"},
            {"time": "19:30-20:30", "activity": "政治教育"},
            {"time": "20:30-21:00", "activity": "新闻联播"},
            {"time": "21:00-21:30", "activity": "个人学习时间"},
            {"time": "21:30-22:00", "activity": "就寝准备"},
            {"time": "19:00-20:00", "activity": "文体活动"},
            {"time": "20:00-21:00", "activity": "思想交流"},
            {"time": "21:00-21:30", "activity": "一日总结"},
            {"time": "19:30-20:30", "activity": "法制教育"},
            {"time": "20:30-21:30", "activity": "安全教育"},
        ],
    }

    # 富文本内容模板
    content_templates = {
        "weapon_equipment": [
            "<p><strong>动用武器装备清单：</strong></p><ul><li>81式自动步枪 20支</li><li>手榴弹训练弹 50枚</li><li>对讲机 10部</li><li>防弹衣 20套</li></ul><p>所有装备状态良好，使用正常。</p>",
            "<p><strong>装备使用情况：</strong></p><ul><li>95式自动步枪 15支</li><li>望远镜 5个</li><li>急救包 10个</li><li>通信设备 8套</li></ul><p>装备完好率100%，满足训练需要。</p>",
            "<p><strong>武器装备动用记录：</strong></p><ul><li>训练用枪械 25支</li><li>弹药模拟器 30个</li><li>防护装备 25套</li><li>通信器材 12套</li></ul><p>装备使用规范，维护及时。</p>",
            "",  # 有些记录可能没有此项
        ],
        "ammunition_fuel": [
            "<p><strong>弹药消耗统计：</strong></p><ul><li>5.8mm训练弹 600发</li><li>手榴弹训练弹 30枚</li></ul><p><strong>油料消耗：</strong></p><ul><li>汽油 50升</li><li>柴油 30升</li></ul>",
            "<p><strong>消耗物资清单：</strong></p><ul><li>实弹 400发</li><li>空包弹 200发</li><li>燃油 80升</li><li>润滑油 5升</li></ul><p>消耗合理，符合训练标准。</p>",
            "<p><strong>训练物资消耗：</strong></p><ul><li>模拟弹药 500发</li><li>车辆用油 60升</li><li>发电机用油 20升</li></ul><p>物资管理规范，账目清楚。</p>",
            "",
        ],
        "work_evaluation": [
            "<p><strong>训练效果评估：</strong></p><p>本次训练组织有序，参训人员积极性高，训练科目完成质量良好。通过训练，有效提升了民兵的军事素质和实战能力。</p><p><strong>存在问题：</strong></p><ul><li>个别人员体能有待提高</li><li>装备操作熟练度需加强</li></ul>",
            "<p><strong>工作总结：</strong></p><p>本次活动达到了预期目标，参训人员表现良好，组织纪律性强。训练内容切合实际，针对性强，取得了良好的训练效果。</p><p><strong>改进建议：</strong></p><ul><li>增加实战化训练内容</li><li>加强安全防护措施</li></ul>",
            "<p><strong>活动评价：</strong></p><p>此次训练任务圆满完成，参训人员士气高昂，训练热情高涨。通过科学组织和精心安排，达到了锻炼队伍、提高能力的目的。</p><p><strong>经验总结：</strong></p><ul><li>理论联系实际效果好</li><li>分层分类训练针对性强</li></ul>",
            "",
        ],
        "other_matters": [
            "<p><strong>其他事项记录：</strong></p><ul><li>安全检查无异常</li><li>装备保养及时</li><li>人员思想稳定</li><li>训练秩序良好</li></ul><p>各项工作有序开展，无安全事故发生。</p>",
            "<p><strong>注意事项：</strong></p><ul><li>天气变化及时调整训练计划</li><li>加强安全教育和防护</li><li>做好后勤保障工作</li></ul><p>所有人员身体健康，精神状态良好。</p>",
            "<p><strong>补充说明：</strong></p><ul><li>训练场地条件良好</li><li>后勤保障到位</li><li>医疗救护准备充分</li><li>通信联络畅通</li></ul><p>为下次训练积累了宝贵经验。</p>",
            "",
        ],
    }

    try:
        # 清除现有的测试数据（可选）
        existing_count = session.query(MilitiaImportantMatter).count()
        print(f"📊 当前数据库中已有 {existing_count} 条记录")

        # 生成89条测试记录
        print("🚀 开始生成89条测试数据...")
        success_count = 0

        for i in range(89):
            try:
                # 随机生成记录时间（过去2年内）
                record_date = fake.date_between(
                    start_date=date.today() - timedelta(days=730), end_date=date.today()
                )

                # 计算星期几
                weekday_names = ["一", "二", "三", "四", "五", "六", "日"]
                weekday = f"星期{weekday_names[record_date.weekday()]}"

                # 随机选择基本信息
                unit = random.choice(units)
                event = random.choice(events)
                weather = random.choice(weather_options)
                duty_officer = random.choice(duty_officers)
                leader_signature = random.choice(leaders)

                # 生成人数统计
                planned_officers = random.randint(2, 8)
                planned_militia = random.randint(15, 50)
                planned_total = planned_officers + planned_militia

                actual_officers = random.randint(
                    max(1, planned_officers - 2), planned_officers
                )
                actual_militia = random.randint(
                    max(10, planned_militia - 8), planned_militia
                )
                actual_total = actual_officers + actual_militia

                # 计算到位率
                attendance_rate = f"{(actual_total / planned_total * 100):.1f}%"

                # 生成动态安排 - 随机选择1-3个时间段
                def generate_schedule(period):
                    schedules = []
                    available_schedules = schedule_templates[period].copy()
                    num_schedules = random.randint(1, min(3, len(available_schedules)))

                    for _ in range(num_schedules):
                        if available_schedules:
                            schedule = random.choice(available_schedules)
                            schedules.append(schedule)
                            available_schedules.remove(schedule)

                    return (
                        json.dumps(schedules, ensure_ascii=False) if schedules else None
                    )

                morning_schedules = generate_schedule("morning")
                afternoon_schedules = generate_schedule("afternoon")
                evening_schedules = generate_schedule("evening")

                # 生成富文本内容（有概率为空）
                weapon_equipment = (
                    random.choice(content_templates["weapon_equipment"])
                    if random.random() > 0.3
                    else None
                )
                ammunition_fuel = (
                    random.choice(content_templates["ammunition_fuel"])
                    if random.random() > 0.4
                    else None
                )
                work_evaluation = (
                    random.choice(content_templates["work_evaluation"])
                    if random.random() > 0.2
                    else None
                )
                other_matters = (
                    random.choice(content_templates["other_matters"])
                    if random.random() > 0.5
                    else None
                )

                # 创建记录
                matter = MilitiaImportantMatter(
                    serial_number=i + 1,
                    record_date=record_date,
                    weekday=weekday,
                    weather=weather,
                    unit=unit,
                    event=event,
                    planned_officers=planned_officers,
                    planned_militia=planned_militia,
                    planned_total=planned_total,
                    actual_officers=actual_officers,
                    actual_militia=actual_militia,
                    actual_total=actual_total,
                    attendance_rate=attendance_rate,
                    morning_schedules=morning_schedules,
                    afternoon_schedules=afternoon_schedules,
                    evening_schedules=evening_schedules,
                    weapon_equipment=weapon_equipment,
                    ammunition_fuel=ammunition_fuel,
                    work_evaluation=work_evaluation,
                    other_matters=other_matters,
                    duty_officer=duty_officer,
                    leader_signature=leader_signature,
                    created_at=datetime.now(),
                    updated_at=datetime.now(),
                )

                session.add(matter)
                success_count += 1

                # 每10条提交一次，避免长事务
                if (i + 1) % 10 == 0:
                    session.commit()
                    print(f"📝 已生成 {i + 1} 条记录...")

            except Exception as e:
                print(f"❌ 生成第 {i + 1} 条记录失败: {str(e)}")
                session.rollback()
                continue

        # 提交剩余的记录
        session.commit()
        print(f"✅ 成功生成 {success_count} 条民兵要事登记本测试数据")

        # 显示最终统计
        final_count = session.query(MilitiaImportantMatter).count()
        print(
            f"📈 数据库中现有 {final_count} 条记录（新增 {final_count - existing_count} 条）"
        )

        # 显示一些样本数据
        print("\n📋 样本数据预览：")
        sample_records = session.query(MilitiaImportantMatter).limit(3).all()
        for record in sample_records:
            print(f"- {record.record_date} | {record.unit} | {record.event}")

    except Exception as e:
        session.rollback()
        print(f"❌ 生成测试数据失败: {str(e)}")
        print(f"📋 错误详情: {type(e).__name__}")
        import traceback

        print(f"🔍 堆栈跟踪: {traceback.format_exc()}")
    finally:
        session.close()


if __name__ == "__main__":
    generate_test_data()
