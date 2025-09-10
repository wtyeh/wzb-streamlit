#!/usr/bin/env python3
"""
民兵外出登记本测试数据生成器
"""

import os
import random
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.database import get_db_session, init_database
from app.models.militia_outing_register import MilitiaOutingRegister


class MilitiaOutingRegisterTestDataGenerator:
    """民兵外出登记本测试数据生成器"""

    def __init__(self):
        self.session = get_db_session()

        # 测试数据配置
        self.names = [
            "张伟",
            "李明",
            "王强",
            "刘军",
            "陈杰",
            "杨勇",
            "赵磊",
            "孙涛",
            "周斌",
            "吴鹏",
            "徐亮",
            "朱峰",
            "马超",
            "胡波",
            "郭宁",
            "何东",
            "高飞",
            "林海",
            "韩冰",
            "曹阳",
            "邓华",
            "范军",
            "方正",
            "龚强",
            "洪涛",
            "季明",
            "江帆",
            "康健",
            "雷震",
            "梁建",
        ]

        self.positions = [
            "连长",
            "副连长",
            "排长",
            "副排长",
            "班长",
            "副班长",
            "战士",
            "通讯员",
            "卫生员",
            "炊事员",
            "驾驶员",
            "修理员",
        ]

        self.outing_reasons = [
            "探亲访友",
            "医疗就诊",
            "出差办事",
            "学习培训",
            "婚丧嫁娶",
            "子女入学",
            "购买物品",
            "处理家务",
            "工作调动",
            "休假旅游",
            "参加会议",
            "法律事务",
            "银行业务",
            "房屋装修",
            "车辆维修",
        ]

        self.locations = [
            "北京市",
            "上海市",
            "广州市",
            "深圳市",
            "杭州市",
            "南京市",
            "成都市",
            "重庆市",
            "西安市",
            "武汉市",
            "天津市",
            "青岛市",
            "大连市",
            "沈阳市",
            "长沙市",
            "郑州市",
            "济南市",
            "哈尔滨市",
            "福州市",
            "厦门市",
            "苏州市",
            "无锡市",
            "宁波市",
            "合肥市",
        ]

        self.units = [
            "第一连",
            "第二连",
            "第三连",
            "第四连",
            "炮兵连",
            "侦察连",
            "通信连",
            "工兵连",
        ]

    def generate_phone_number(self):
        """生成随机手机号码"""
        prefixes = ["138", "139", "186", "187", "188", "189", "135", "136", "137"]
        prefix = random.choice(prefixes)
        suffix = "".join([str(random.randint(0, 9)) for _ in range(8)])
        return f"{prefix}{suffix}"

    def generate_test_data(self, count: int = 50):
        """生成测试数据"""
        print(f"开始生成 {count} 条民兵外出登记本测试数据...")

        try:
            created_count = 0
            current_year = datetime.now().year

            for i in range(count):
                # 基本信息
                name = random.choice(self.names)
                position = random.choice(self.positions)
                outing_reason = random.choice(self.outing_reasons)
                outing_location = random.choice(self.locations)

                # 生成外出时间（最近一年内）
                start_date = datetime.now() - timedelta(days=365)
                end_date = datetime.now()
                time_between = end_date - start_date
                days_between = time_between.days
                random_days = random.randrange(days_between)
                outing_date = (start_date + timedelta(days=random_days)).date()

                # 生成拟外出时间（外出时间后1-30天）
                planned_return_days = random.randint(1, 30)
                planned_return_date = outing_date + timedelta(days=planned_return_days)

                # 生成归队时间（70%的人已经归队）
                actual_return_date = None
                if random.random() < 0.7:
                    # 已归队，在拟外出时间前后几天
                    return_days_offset = random.randint(-3, 7)
                    actual_return_date = planned_return_date + timedelta(
                        days=return_days_offset
                    )
                    # 确保归队时间不早于外出时间
                    if actual_return_date <= outing_date:
                        actual_return_date = outing_date + timedelta(days=1)

                # 联系电话
                contact_phone = self.generate_phone_number()

                # 管理信息
                unit_filter = random.choice(self.units)
                year = random.choice([current_year - 1, current_year])

                # 备注（30%的记录有备注）
                remarks = None
                if random.random() < 0.3:
                    remarks_list = [
                        "已批准外出",
                        "紧急事务",
                        "按时归队",
                        "延期归队",
                        "特殊情况",
                        "需要跟踪",
                        "重要事由",
                    ]
                    remarks = random.choice(remarks_list)

                # 创建记录
                register_data = {
                    "name": name,
                    "position": position,
                    "outing_reason": outing_reason,
                    "outing_location": outing_location,
                    "outing_date": outing_date,
                    "planned_return_date": planned_return_date,
                    "actual_return_date": actual_return_date,
                    "contact_phone": contact_phone,
                    "unit_filter": unit_filter,
                    "year": year,
                    "remarks": remarks,
                }

                try:
                    register = MilitiaOutingRegister(**register_data)
                    self.session.add(register)
                    created_count += 1

                    if (i + 1) % 10 == 0:
                        print(f"已生成 {i + 1} 条数据...")

                except Exception as e:
                    print(f"创建第 {i + 1} 条记录失败: {str(e)}")
                    continue

            # 提交数据
            self.session.commit()
            print(f"✅ 成功生成 {created_count} 条民兵外出登记本测试数据")

            # 显示统计信息
            self.show_statistics()

        except Exception as e:
            self.session.rollback()
            print(f"❌ 数据生成失败: {str(e)}")
        finally:
            self.session.close()

    def show_statistics(self):
        """显示生成数据的统计信息"""
        print("\n📊 数据统计:")

        # 总数统计
        total_count = self.session.query(MilitiaOutingRegister).count()
        print(f"总记录数: {total_count}")

        # 按年度统计
        year_stats = {}
        registers = self.session.query(MilitiaOutingRegister).all()
        for register in registers:
            year = register.year or "未知"
            year_stats[year] = year_stats.get(year, 0) + 1

        print("按年度分布:")
        for year, count in sorted(year_stats.items()):
            print(f"  {year}年: {count}条")

        # 按单位统计
        unit_stats = {}
        for register in registers:
            unit = register.unit_filter or "未知"
            unit_stats[unit] = unit_stats.get(unit, 0) + 1

        print("按单位分布:")
        for unit, count in sorted(unit_stats.items()):
            print(f"  {unit}: {count}条")

        # 归队状态统计
        returned_count = sum(1 for r in registers if r.actual_return_date)
        not_returned_count = total_count - returned_count
        print(f"归队状态:")
        print(f"  已归队: {returned_count}人")
        print(f"  未归队: {not_returned_count}人")

    def clear_test_data(self):
        """清空测试数据"""
        try:
            count = self.session.query(MilitiaOutingRegister).count()
            if count > 0:
                confirm = input(
                    f"确认要删除所有 {count} 条民兵外出登记本数据吗？(y/N): "
                )
                if confirm.lower() == "y":
                    self.session.query(MilitiaOutingRegister).delete()
                    self.session.commit()
                    print(f"✅ 已清空所有 {count} 条数据")
                else:
                    print("❌ 操作已取消")
            else:
                print("📝 数据表为空，无需清空")
        except Exception as e:
            self.session.rollback()
            print(f"❌ 清空数据失败: {str(e)}")
        finally:
            self.session.close()


def main():
    """主函数"""
    print("🎖️ 民兵外出登记本测试数据生成器")
    print("=" * 50)

    # 初始化数据库
    init_database()

    generator = MilitiaOutingRegisterTestDataGenerator()

    if len(sys.argv) > 1:
        if sys.argv[1] == "clear":
            generator.clear_test_data()
            return
        elif sys.argv[1].isdigit():
            count = int(sys.argv[1])
            generator.generate_test_data(count)
            return

    # 默认生成50条数据
    generator.generate_test_data(50)


if __name__ == "__main__":
    main()
