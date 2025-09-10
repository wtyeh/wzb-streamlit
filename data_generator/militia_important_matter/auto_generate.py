#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动生成民兵要事登记本测试数据
"""

import os
import sys

# 添加项目根目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

import random
from datetime import datetime, timedelta

from app.database import get_db_context, init_db
from app.services.militia_important_matter_service import MilitiaImportantMatterService
from faker import Faker

# 初始化 Faker，使用中文本地化
fake = Faker("zh_CN")


def generate_test_data():
    """自动生成100条测试数据"""
    print("🚀 开始生成民兵要事登记本测试数据...")

    try:
        # 初始化数据库
        print("📊 初始化数据库...")
        init_db()

        # 初始化服务
        print("🔧 初始化服务...")
        service = MilitiaImportantMatterService()

        # 单位列表
        units = [
            "第一民兵连",
            "第二民兵连",
            "第三民兵连",
            "第四民兵连",
            "第五民兵连",
            "民兵应急分队",
            "民兵通信分队",
            "民兵医疗分队",
            "民兵工兵分队",
            "民兵侦察分队",
            "城北街道民兵营",
            "城南街道民兵营",
            "城东街道民兵营",
            "城西街道民兵营",
            "开发区民兵连",
            "工业园区民兵连",
            "高新区民兵连",
        ]

        # 事件类型列表
        events = [
            "应急演练",
            "军事训练",
            "政治教育",
            "技能培训",
            "装备检查",
            "巡逻任务",
            "抢险救灾",
            "维稳执勤",
            "军民共建",
            "国防教育",
            "战备检查",
            "实弹射击",
            "野外拉练",
            "医疗救护",
            "通信保障",
        ]

        # 值班干部列表
        officers = [
            "张连长",
            "李指导员",
            "王副连长",
            "刘参谋",
            "陈班长",
            "赵排长",
            "孙副班长",
            "周连长",
            "吴指导员",
            "郑副连长",
            "马参谋",
            "朱班长",
            "许排长",
            "何副班长",
            "吕连长",
        ]

        created_count = 0

        print("📝 开始生成记录...")
        for i in range(100):
            try:
                # 生成基础数据
                record_date = fake.date_between(start_date="-2y", end_date="today")
                unit = random.choice(units)
                event = random.choice(events)
                duty_officer = random.choice(officers)

                # 生成人员数据
                should_attend = random.randint(20, 100)
                actual_attend = random.randint(int(should_attend * 0.7), should_attend)
                attendance_rate = (
                    round(actual_attend / should_attend * 100, 1)
                    if should_attend > 0
                    else 0
                )

                # 生成详细时间段数据
                time_slots = {}
                for slot in ["morning", "afternoon", "evening"]:
                    should_count = random.randint(5, 30)
                    actual_count = random.randint(int(should_count * 0.8), should_count)
                    time_slots[f"{slot}_should_attend"] = should_count
                    time_slots[f"{slot}_actual_attend"] = actual_count
                    time_slots[f"{slot}_attendance_rate"] = (
                        round(actual_count / should_count * 100, 1)
                        if should_count > 0
                        else 0
                    )

                # 生成富文本内容
                equipment_usage = f"<p>本次{event}动用装备情况：</p><ul><li>轻武器：{random.randint(10, 50)}支</li><li>弹药：{random.randint(100, 500)}发</li><li>车辆：{random.randint(2, 10)}辆</li></ul>"

                training_ammo = f"<p>训练弹药消耗：</p><ul><li>步枪弹：{random.randint(50, 200)}发</li><li>手榴弹：{random.randint(5, 20)}枚</li><li>信号弹：{random.randint(2, 10)}发</li></ul>"

                fuel_consumption = f"<p>油料消耗统计：</p><ul><li>汽油：{random.randint(50, 300)}升</li><li>柴油：{random.randint(100, 500)}升</li></ul>"

                work_review = f"<p>{event}工作讲评：</p><p>1. 参训人员态度端正，训练积极性高</p><p>2. 各项训练科目完成情况良好</p><p>3. 需要加强的方面：装备维护保养</p>"

                other_matters = f"<p>其他事项：</p><p>1. 天气状况：{random.choice(['晴', '多云', '小雨'])}</p><p>2. 安全情况：无安全事故</p><p>3. 备注：训练效果达到预期目标</p>"

                matter_data = {
                    "record_date": record_date,
                    "unit": unit,
                    "event": event,
                    "duty_officer": duty_officer,
                    "should_attend": should_attend,
                    "actual_attend": actual_attend,
                    "attendance_rate": attendance_rate,
                    # 时间段数据
                    **time_slots,
                    # 富文本字段
                    "equipment_usage": equipment_usage,
                    "training_ammo": training_ammo,
                    "fuel_consumption": fuel_consumption,
                    "work_review": work_review,
                    "other_matters": other_matters,
                    # 签名
                    "recorder_signature": fake.name(),
                    "reviewer_signature": fake.name(),
                    "approver_signature": fake.name(),
                }

                # 创建记录
                service.create_matter(matter_data)
                created_count += 1

                if (i + 1) % 10 == 0:
                    print(f"✅ 已生成 {i + 1} 条记录...")

            except Exception as e:
                print(f"❌ 生成第 {i + 1} 条记录时出错：{e}")
                import traceback

                print(traceback.format_exc())
                continue

        print(f"🎉 成功生成 {created_count} 条民兵要事登记本测试数据！")

        # 显示统计信息
        total_count = service.get_matters_count()
        print(f"📊 数据库中现有总记录数：{total_count}")

    except Exception as e:
        print(f"❌ 生成数据时发生严重错误：{e}")
        import traceback

        print(traceback.format_exc())


if __name__ == "__main__":
    generate_test_data()
    generate_test_data()
