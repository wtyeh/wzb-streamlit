"""
基层武装工作要事志测试数据生成器
"""

import random
import sys
from datetime import datetime
from pathlib import Path

from faker import Faker

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from app.database import init_database
from app.services.grassroots_armed_work_record_service import (
    grassroots_armed_work_record_service,
)

# 创建Faker实例
fake = Faker("zh_CN")


class GrassrootsArmedWorkRecordGenerator:
    """基层武装工作要事志数据生成器"""

    def __init__(self):
        self.year_range = list(range(2020, 2025))  # 2020-2024年
        self.month_range = list(range(1, 13))  # 1-12月
        self.week_range = list(range(1, 6))  # 1-5周
        self.existing_combinations = set()

        # 工作内容模板
        self.work_content_templates = [
            # 训练类
            "<h3>🎯 本周训练任务</h3><ul><li><strong>基础军事训练</strong>：进行队列训练、体能训练和武器装备训练</li><li><strong>专业技能训练</strong>：开展通信、医疗救护、爆破等专业技能训练</li><li><strong>战术训练</strong>：组织小分队战术演练和协同作战训练</li></ul><h3>💪 训练成果</h3><p>参训民兵精神饱满，训练积极性高，基本动作规范到位，专业技能不断提升。</p>",
            "<h3>🎖️ 军事训练情况</h3><ul><li><strong>射击训练</strong>：组织轻武器射击训练，提高射击精度</li><li><strong>战备拉动</strong>：进行应急集结和快速机动训练</li><li><strong>联合演习</strong>：参与上级组织的联合军事演习</li></ul><h3>📈 训练效果</h3><p>通过系统训练，民兵整体素质明显提升，应急反应能力和协同作战能力大幅增强。</p>",
            # 教育类
            "<h3>📚 政治教育活动</h3><ul><li><strong>理论学习</strong>：学习党的最新理论方针政策</li><li><strong>爱国主义教育</strong>：开展革命传统和爱国主义教育</li><li><strong>法制教育</strong>：学习相关法律法规和军事条令</li></ul><h3>🎯 教育成效</h3><p>民兵思想政治觉悟不断提高，爱国热情和献身精神进一步增强。</p>",
            "<h3>🏛️ 思想政治工作</h3><ul><li><strong>思想动态调研</strong>：了解掌握民兵思想动态</li><li><strong>谈心谈话</strong>：与重点对象进行谈心谈话</li><li><strong>典型培树</strong>：培养和宣传先进典型</li></ul><h3>✨ 工作成果</h3><p>民兵队伍思想稳定，凝聚力战斗力不断增强，涌现出一批训练尖子和工作标兵。</p>",
            # 管理类
            "<h3>📋 日常管理工作</h3><ul><li><strong>人员管理</strong>：完善民兵档案资料，做好人员动态管理</li><li><strong>装备管理</strong>：检查维护装备器材，确保完好率</li><li><strong>制度建设</strong>：建立健全各项规章制度</li></ul><h3>🔧 管理成效</h3><p>各项管理制度不断完善，民兵队伍管理更加规范化、制度化。</p>",
            "<h3>🗂️ 组织建设工作</h3><ul><li><strong>组织调整</strong>：根据任务需要调整民兵组织编成</li><li><strong>骨干培养</strong>：加强民兵骨干队伍建设</li><li><strong>制度完善</strong>：修订完善各类管理制度</li></ul><h3>🎯 建设成果</h3><p>民兵组织更加健全，骨干队伍素质不断提升，各项制度更加完善。</p>",
            # 保障类
            "<h3>🛡️ 战备保障工作</h3><ul><li><strong>战备检查</strong>：定期检查战备物资和器材装备</li><li><strong>应急预案</strong>：修订完善各类应急预案</li><li><strong>值班值勤</strong>：严格执行值班值勤制度</li></ul><h3>⚡ 保障能力</h3><p>战备保障能力不断提升，应急响应机制更加完善，确保关键时刻拉得出、用得上。</p>",
            "<h3>🏥 后勤保障工作</h3><ul><li><strong>物资管理</strong>：做好各类物资的采购、存储和发放</li><li><strong>设施维护</strong>：对营房设施进行维护保养</li><li><strong>生活保障</strong>：做好民兵训练期间的生活保障</li></ul><h3>💯 保障效果</h3><p>后勤保障体系不断完善，有力支撑了各项军事训练和任务执行。</p>",
            # 协调类
            "<h3>🤝 军地协调工作</h3><ul><li><strong>部门联系</strong>：与相关部门建立良好协作关系</li><li><strong>资源整合</strong>：统筹军地资源支持民兵建设</li><li><strong>信息沟通</strong>：及时上报下达各类信息</li></ul><h3>🌟 协调成果</h3><p>军地协调机制不断完善，各方支持力度加大，形成了共建共管的良好局面。</p>",
            # 安全类
            "<h3>🛡️ 安全保卫工作</h3><ul><li><strong>安全检查</strong>：定期开展安全隐患排查</li><li><strong>安全教育</strong>：强化民兵安全意识教育</li><li><strong>应急处置</strong>：完善各类安全应急预案</li></ul><h3>🔒 安全成效</h3><p>安全管理制度不断完善，安全形势总体稳定，未发生重大安全事故。</p>",
        ]

        # 备注模板
        self.remarks_templates = [
            "<p><strong>工作亮点：</strong>本周训练质量较高，民兵参训积极性明显提升。</p>",
            "<p><strong>存在问题：</strong>个别民兵出勤率不够理想，需要进一步加强管理。</p>",
            "<p><strong>改进措施：</strong>加强与民兵所在单位的沟通协调，提高参训保障水平。</p>",
            "<p><strong>下步打算：</strong>继续深化训练内容，提高训练针对性和实效性。</p>",
            "<p><strong>经验总结：</strong>通过创新训练方法，有效激发了民兵训练热情。</p>",
            "<p><strong>工作建议：</strong>建议上级加大对基层武装工作的支持力度。</p>",
            "<p><strong>特殊情况：</strong>本周因天气原因，部分室外训练改为室内理论学习。</p>",
            "<p><strong>表彰情况：</strong>对表现突出的民兵进行了通报表扬，起到了良好的激励作用。</p>",
        ]

        # 填报人名单
        self.reporters = [
            "张军华",
            "李建国",
            "王志强",
            "刘国防",
            "陈卫民",
            "赵军务",
            "孙保国",
            "周建军",
            "吴国强",
            "郑卫华",
            "马军政",
            "朱建设",
            "胡国庆",
            "林军民",
            "徐保军",
            "曹建华",
            "邓国安",
            "韩军强",
            "冯建民",
            "蒋卫国",
        ]

    def _get_random_work_content(self) -> str:
        """获取随机工作内容"""
        return random.choice(self.work_content_templates)

    def _get_random_remarks(self) -> str:
        """获取随机备注"""
        # 30%概率没有备注
        if random.random() < 0.3:
            return None
        return random.choice(self.remarks_templates)

    def _generate_unique_time(self) -> tuple:
        """生成唯一的年月周组合"""
        max_attempts = 100
        for _ in range(max_attempts):
            year = random.choice(self.year_range)
            month = random.choice(self.month_range)
            week = random.choice(self.week_range)

            combination = (year, month, week)
            if combination not in self.existing_combinations:
                self.existing_combinations.add(combination)
                return combination

        # 如果无法生成唯一组合，抛出异常
        raise ValueError("无法生成更多唯一的年月周组合")

    def _generate_cadre_info(self) -> dict:
        """生成专武干部信息"""
        total = random.randint(2, 8)
        present = random.randint(1, total)

        return {
            "total": total,
            "present": present,
            "details": {
                "专武干部": present,
                "兼职干部": total - present,
                "主要职责": "负责民兵组织建设、军事训练、战备执勤等工作",
            },
        }

    def _generate_militia_team_info(self) -> dict:
        """生成民兵分队信息"""
        total = random.randint(50, 200)
        present = random.randint(int(total * 0.7), total)

        return {
            "total": total,
            "present": present,
            "teams": {
                "基干民兵": random.randint(30, 80),
                "普通民兵": random.randint(20, 60),
                "预备役": random.randint(10, 40),
            },
            "specialties": ["通信分队", "医疗救护分队", "工兵分队", "防化分队"],
        }

    def _generate_main_work_info(self) -> dict:
        """生成主要工作信息"""
        return {
            "content": self._get_random_work_content(),
            "key_points": [
                "训练任务完成情况良好",
                "民兵队伍建设不断加强",
                "各项保障工作有力有效",
            ],
            "completion_rate": random.randint(85, 100),
        }

    def generate_single_record(self) -> dict:
        """生成单条记录数据"""
        try:
            year, month, week = self._generate_unique_time()

            record_data = {
                # 基本时间信息
                "year": year,
                "month": month,
                "week": week,
                "date": f"{year}-{month:02d}-{random.randint(1, 28):02d}",
                "reporter": random.choice(self.reporters),
                # 专武干部情况
                "director_quota": 1,
                "director_current": random.choice([0, 1]),
                "director_leave_days": random.randint(0, 5),
                "vice_director_quota": random.randint(1, 2),
                "vice_director_current": random.randint(1, 2),
                "vice_director_leave_days": random.randint(0, 3),
                "officer_quota": random.randint(2, 4),
                "officer_current": random.randint(1, 4),
                "officer_leave_days": random.randint(0, 8),
                # 基层民兵分队情况
                "emergency_team_name": "应急分队",
                "emergency_team_quota": random.randint(10, 15),
                "emergency_team_current": random.randint(8, 15),
                "emergency_team_leave": random.randint(0, 3),
                "support_team_name": "支援分队",
                "support_team_quota": random.randint(10, 15),
                "support_team_current": random.randint(8, 15),
                "support_team_leave": random.randint(0, 3),
                "other_team_name": "其他分队",
                "other_team_quota": random.randint(8, 12),
                "other_team_current": random.randint(6, 12),
                "other_team_leave": random.randint(0, 2),
                # 民兵工作
                "militia_organization_progress": self._get_random_work_content(),
                "militia_training_situation": "按计划组织开展军事训练，提高民兵军事素质。",
                # 兵员征集
                "recruitment_publicity": "积极开展征兵宣传工作，营造良好征兵氛围。",
                "military_registration_total": random.randint(100, 300),
                "military_registration_registered": random.randint(80, 250),
                "recruitment_task_count": random.randint(5, 20),
                "recruitment_signup_count": random.randint(10, 30),
                "recruitment_college_count": random.randint(3, 15),
                "recruitment_graduate_count": random.randint(2, 10),
                "recruitment_highschool_count": random.randint(5, 20),
                "precheck_situation": "初审初检工作有序进行，严格按照标准执行。",
                "visit_investigation": "深入开展走访调查，全面了解应征青年基本情况。",
                "farewell_followup": "热烈欢送新兵入伍，做好后续跟踪服务工作。",
                # 战备执勤
                "duty_team_quota": random.randint(10, 15),
                "duty_team_current": random.randint(8, 15),
                "duty_plan_revised": random.choice([True, False]),
                "duty_education_count": random.randint(1, 5),
                "equipment_check_rate": random.uniform(85.0, 100.0),
                # 灾害/安全事故/疫情
                "disaster_situation": "辖区安全稳定，未发生重大灾害事故。",
                "militia_deployment": "民兵队伍时刻准备，能够快速响应各类突发情况。",
                # 动员准备
                "mobilization_survey_progress": "国防动员潜力调查工作稳步推进。",
                "mobilization_demand_implementation": "认真落实上级下达的各项动员需求。",
                "mobilization_drill": "组织开展动员演练，检验动员能力。",
                "retired_reserve_registration": "做好退役士兵预备役登记管理工作。",
                "tech_reserve_registration": "加强技术人员预备役登记建档工作。",
                "material_reserve": "军民通用物资装备储备管理规范有序。",
                # 学习教育
                "security_check_count": random.randint(1, 3),
                "meeting_count": random.randint(2, 8),
                "meeting_person_count": random.randint(20, 50),
                "political_education_count": random.randint(2, 6),
                "political_education_person_count": random.randint(30, 80),
                "theory_study_count": random.randint(1, 4),
                "theory_study_person_count": random.randint(20, 60),
                "instructor_teaching_count": random.randint(1, 3),
                "instructor_teaching_person_count": random.randint(25, 70),
                # 双拥工作
                "military_support": "深入开展拥军优属活动，营造军民团结良好氛围。",
                "rural_rejuvenation": "积极参与乡村振兴工作，发挥民兵作用。",
                "rights_protection": "认真做好涉军维权工作，维护军人军属合法权益。",
                "honor_medal_count": random.randint(5, 20),
                "commendation_count": random.randint(1, 8),
                "defense_education_count": random.randint(2, 6),
                "other_activities": "开展多样化双拥活动，增进军民感情。",
                # 军事设施保护
                "facility_count": random.randint(1, 5),
                "facility_intact": random.choice([True, False]),
            }

            return record_data

        except Exception as e:
            print(f"❌ 生成记录数据失败: {str(e)}")
            return None

    def generate_records(self, count: int = 50) -> tuple[int, int]:
        """生成指定数量的记录"""
        print(f"🚀 开始生成 {count} 条基层武装工作要事志记录...")

        success_count = 0
        error_count = 0

        # 首先获取已存在的记录，避免重复
        try:
            existing_records = grassroots_armed_work_record_service.get_all_records()
            for record in existing_records:
                self.existing_combinations.add((record.year, record.month, record.week))
            print(f"📋 已存在 {len(existing_records)} 条记录，将避免重复生成")
        except Exception as e:
            print(f"⚠️ 获取已存在记录失败: {str(e)}")

        for i in range(count):
            try:
                # 生成记录数据
                record_data = self.generate_single_record()
                if record_data is None:
                    error_count += 1
                    continue

                # 创建记录
                new_record = grassroots_armed_work_record_service.create_record(
                    record_data
                )
                success_count += 1

                # 显示进度
                if (i + 1) % 10 == 0 or (i + 1) == count:
                    print(
                        f"📊 进度: {i + 1}/{count} ({((i + 1)/count)*100:.1f}%) - 成功: {success_count}, 失败: {error_count}"
                    )

            except ValueError as e:
                if "已存在" in str(e):
                    error_count += 1
                    continue
                else:
                    print(f"❌ 数据验证失败 (第{i+1}条): {str(e)}")
                    error_count += 1
            except Exception as e:
                print(f"❌ 创建记录失败 (第{i+1}条): {str(e)}")
                error_count += 1

        return success_count, error_count

    def print_generation_summary(self, success_count: int, error_count: int):
        """打印生成汇总信息"""
        total_count = success_count + error_count
        success_rate = (success_count / total_count * 100) if total_count > 0 else 0

        print("\n" + "=" * 60)
        print("📊 基层武装工作要事志数据生成完成汇总")
        print("=" * 60)
        print(f"✅ 成功生成: {success_count} 条记录")
        print(f"❌ 生成失败: {error_count} 条记录")
        print(f"📈 成功率: {success_rate:.1f}%")

        if success_count > 0:
            try:
                # 获取统计信息
                stats = grassroots_armed_work_record_service.get_statistics()
                print(f"📋 数据库总记录数: {stats['total_records']}")

                if stats["year_stats"]:
                    print("\n📅 各年份记录分布:")
                    for year, count in sorted(stats["year_stats"].items()):
                        print(f"  • {year}年: {count} 条记录")

            except Exception as e:
                print(f"⚠️ 获取统计信息失败: {str(e)}")

        print("=" * 60)


def main():
    """主函数"""
    print("🎖️ 基层武装工作要事志测试数据生成器")
    print("=" * 60)

    try:
        # 初始化数据库
        print("🔧 正在初始化数据库...")
        init_database()
        print("✅ 数据库初始化完成")

        # 创建生成器
        generator = GrassrootsArmedWorkRecordGenerator()

        # 询问用户生成数量
        while True:
            try:
                choice = input(
                    "\n请选择生成模式:\n1. 快速生成(5条记录)\n2. 标准生成(50条记录)\n3. 自定义数量\n请输入选择 (1-3): "
                ).strip()

                if choice == "1":
                    count = 5
                    break
                elif choice == "2":
                    count = 50
                    break
                elif choice == "3":
                    count = int(input("请输入要生成的记录数量: ").strip())
                    if count <= 0:
                        print("❌ 数量必须大于0")
                        continue
                    break
                else:
                    print("❌ 无效选择，请重新输入")
            except ValueError:
                print("❌ 请输入有效的数字")

        # 生成数据
        success_count, error_count = generator.generate_records(count)

        # 打印汇总
        generator.print_generation_summary(success_count, error_count)

    except KeyboardInterrupt:
        print("\n\n⚠️ 用户中断操作")
    except Exception as e:
        print(f"\n❌ 程序执行失败: {str(e)}")


if __name__ == "__main__":
    main()
