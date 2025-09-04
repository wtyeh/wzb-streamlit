"""
民兵干部花名册测试数据生成器
"""
import sys
from pathlib import Path
from datetime import datetime, date
import random

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from app.database import init_database
from app.services.militia_officer_roster_service import militia_officer_roster_service


def generate_test_militia_officer_rosters():
    """生成民兵干部花名册测试数据"""
    
    print("初始化数据库...")
    init_database()
    
    # 测试数据
    test_rosters = [
        {
            'name': '张军',
            'position': '民兵连长',
            'gender': '男',
            'birth_date': date(1985, 3, 15),
            'ethnicity': '汉族',
            'political_status': '党员',
            'education_level': '本科',
            'work_unit': '市政府',
            'work_position': '科员',
            'address': '北京市朝阳区建国路123号',
            'contact_phone': '13801234567',
            'id_number': '110101198503151234',
            'email': 'zhangjun@example.com',
            'year': datetime.now().year,
            'unit_filter': '朝阳区人武部'
        },
        {
            'name': '李红',
            'position': '民兵副连长',
            'gender': '女',
            'birth_date': date(1988, 7, 20),
            'ethnicity': '汉族',
            'political_status': '团员',
            'education_level': '大专',
            'work_unit': '教育局',
            'work_position': '教师',
            'address': '北京市朝阳区望京街道456号',
            'contact_phone': '13902345678',
            'id_number': '110101198807201234',
            'email': 'lihong@example.com',
            'year': datetime.now().year,
            'unit_filter': '朝阳区人武部'
        },
        {
            'name': '王强',
            'position': '民兵排长',
            'gender': '男',
            'birth_date': date(1990, 11, 8),
            'ethnicity': '回族',
            'political_status': '群众',
            'education_level': '高中',
            'work_unit': '建筑公司',
            'work_position': '工程师',
            'address': '北京市海淀区中关村大街789号',
            'contact_phone': '13703456789',
            'id_number': '110101199011081234',
            'email': 'wangqiang@example.com',
            'year': datetime.now().year,
            'unit_filter': '海淀区人武部'
        },
        {
            'name': '刘丽',
            'position': '民兵班长',
            'gender': '女',
            'birth_date': date(1992, 5, 12),
            'ethnicity': '汉族',
            'political_status': '党员',
            'education_level': '中专',
            'work_unit': '医院',
            'work_position': '护士',
            'address': '北京市西城区西单北大街321号',
            'contact_phone': '13604567890',
            'id_number': '110101199205121234',
            'email': 'liuli@example.com',
            'year': datetime.now().year,
            'unit_filter': '西城区人武部'
        },
        {
            'name': '陈伟',
            'position': '民兵副班长',
            'gender': '男',
            'birth_date': date(1987, 9, 25),
            'ethnicity': '满族',
            'political_status': '民主党派',
            'education_level': '研究生',
            'work_unit': '科研院所',
            'work_position': '研究员',
            'address': '北京市丰台区南四环东路654号',
            'contact_phone': '13505678901',
            'id_number': '110101198709251234',
            'email': 'chenwei@example.com',
            'year': datetime.now().year,
            'unit_filter': '丰台区人武部'
        }
    ]
    
    created_count = 0
    for roster_data in test_rosters:
        try:
            roster = militia_officer_roster_service.create_roster(roster_data)
            created_count += 1
            print(f"✅ 创建成功: {roster.name} - {roster.position}")
        except Exception as e:
            print(f"❌ 创建失败: {roster_data['name']} - {str(e)}")
    
    print(f"\n🎉 总共创建了 {created_count} 条民兵干部花名册记录！")


if __name__ == "__main__":
    print("开始生成民兵干部花名册测试数据...")
    generate_test_militia_officer_rosters()
