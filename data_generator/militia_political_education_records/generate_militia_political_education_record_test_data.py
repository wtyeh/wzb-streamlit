"""
民兵政治教育记录本测试数据生成器
"""

import os
import random
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

from faker import Faker

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from app.database import get_db_session
from app.models.militia_political_education_record import (
    MilitiaPoliticalEducationRecord,
)

# 创建Faker实例
fake = Faker("zh_CN")


def generate_test_data():
    """生成测试数据"""
    session = get_db_session()

    # 授课名称选项
    lesson_names = [
        "党的二十大精神学习",
        "习近平新时代中国特色社会主义思想专题讲座",
        "国防教育专题",
        "爱国主义教育",
        "军事理论学习",
        "国际形势分析",
        "党史学习教育",
        "新中国史学习",
        "改革开放史学习",
        "社会主义发展史学习",
        "民兵职责使命教育",
        "军民融合发展战略学习",
        "国家安全教育",
        "反恐维稳教育",
        "应急救援知识培训",
        "网络安全教育",
        "意识形态工作专题",
        "廉政教育专题",
        "法律法规学习",
        "民兵条例学习",
        "军事训练安全教育",
        "保密教育专题",
        "民族团结教育",
        "环境保护教育",
        "乡村振兴战略学习",
    ]

    # 授课人选项
    instructors = [
        "张政委",
        "李部长",
        "王教授",
        "陈主任",
        "刘干事",
        "赵书记",
        "孙局长",
        "周主席",
        "吴科长",
        "郑副部长",
        "冯处长",
        "褚主管",
        "卫领导",
        "蒋专家",
        "韩教官",
        "杨顾问",
        "朱指导",
        "秦讲师",
        "尤主讲",
        "许学者",
    ]

    # 授课地点选项
    locations = [
        "县人武部会议室",
        "镇政府大会议室",
        "村委会会议室",
        "民兵训练基地",
        "县党校教室",
        "文化活动中心",
        "社区服务中心",
        "乡政府会议厅",
        "军分区礼堂",
        "县委党校",
        "镇文化站",
        "村民活动室",
        "综合服务大厅",
        "青少年活动中心",
        "老年活动中心",
    ]

    # 参加单位选项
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

    # 主要内容模板
    content_templates = [
        """<h2>课程内容概述</h2>
<p>本次授课主要围绕{topic}展开，深入学习相关理论知识和实践要求。</p>
<h3>主要内容包括：</h3>
<ul>
<li>理论学习与解读</li>
<li>实际案例分析</li>
<li>讨论交流环节</li>
<li>总结与展望</li>
</ul>
<p>通过本次学习，大家对{topic}有了更深入的理解和认识。</p>""",
        
        """<h2>学习重点</h2>
<p>本次政治教育课程重点学习{topic}的重要意义和核心要求。</p>
<h3>学习要点：</h3>
<ol>
<li>深入理解基本理论</li>
<li>掌握实践方法</li>
<li>明确工作要求</li>
<li>提高思想认识</li>
</ol>
<p><strong>课程总结：</strong>全体参训人员认真学习，积极参与讨论，取得了良好的教育效果。</p>""",
        
        """<h2>专题讲座纪要</h2>
<p>围绕{topic}这一重要主题，组织开展专题学习教育。</p>
<h3>讲座内容：</h3>
<ul>
<li><strong>第一部分：</strong>理论基础讲解</li>
<li><strong>第二部分：</strong>实践经验分享</li>
<li><strong>第三部分：</strong>互动问答环节</li>
</ul>
<p>参训人员表现积极，学习效果显著，达到了预期的教育目标。</p>""",

        """<h2>教育培训记录</h2>
<p>组织开展{topic}专题教育培训活动。</p>
<h3>培训流程：</h3>
<ol>
<li>开场致辞与动员</li>
<li>主题内容讲解</li>
<li>分组讨论交流</li>
<li>成果汇报展示</li>
<li>总结评价反馈</li>
</ol>
<p><em>备注：</em>本次培训取得圆满成功，参训人员收获颇丰。</p>""",

        """<h2>理论学习活动</h2>
<p>深入学习贯彻{topic}相关精神，提高思想政治素质。</p>
<h3>学习形式：</h3>
<ul>
<li>集中授课学习</li>
<li>个人自主研读</li>
<li>小组研讨交流</li>
<li>心得体会分享</li>
</ul>
<p>通过多种形式的学习，进一步统一了思想，凝聚了共识，增强了使命感和责任感。</p>"""
    ]

    try:
        # 清除现有的测试数据（可选）
        existing_count = session.query(MilitiaPoliticalEducationRecord).count()
        print(f"📊 当前数据库中已有 {existing_count} 条记录")
        
        # 生成100条测试记录
        print("🚀 开始生成测试数据...")
        success_count = 0
        
        for i in range(100):
            try:
                # 随机生成授课时间（过去2年内）
                lesson_date = fake.date_between(
                    start_date=date.today() - timedelta(days=730), end_date=date.today()
                )

                lesson_name = random.choice(lesson_names)
                instructor = random.choice(instructors)
                location = random.choice(locations)
                unit = random.choice(units)
                participant_count = random.randint(15, 80)

                # 生成主要内容，确保HTML格式正确
                content_template = random.choice(content_templates)
                main_content = content_template.format(topic=lesson_name)
                
                # 验证HTML内容长度，避免过长
                if len(main_content) > 2000:
                    main_content = main_content[:2000] + "..."

                # 创建记录
                record = MilitiaPoliticalEducationRecord(
                    lesson_name=lesson_name,
                    instructor=instructor,
                    lesson_date=lesson_date,
                    lesson_location=location,
                    participating_unit=unit,
                    participant_count=participant_count,
                    main_content=main_content,
                    remarks=(
                        fake.text(max_nb_chars=100)
                        if random.choice([True, False])
                        else None
                    ),
                    created_at=datetime.now(),
                    updated_at=datetime.now(),
                    is_deleted=False,
                )

                session.add(record)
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
        print(f"✅ 成功生成 {success_count} 条民兵政治教育记录测试数据")
        
        # 显示最终统计
        final_count = session.query(MilitiaPoliticalEducationRecord).count()
        print(f"📈 数据库中现有 {final_count} 条记录（新增 {final_count - existing_count} 条）")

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
