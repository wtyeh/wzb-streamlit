"""
测试民兵干部花名册功能
"""
import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.database import init_database
from app.services.militia_officer_roster_service import militia_officer_roster_service

def test_militia_officer_roster():
    """测试民兵干部花名册功能"""
    
    print("初始化数据库...")
    init_database()
    
    print("创建测试数据...")
    
    test_data = {
        'name': '测试干部',
        'position': '民兵连长',
        'gender': '男',
        'birth_date': '1985-03-15',
        'ethnicity': '汉族',
        'political_status': '党员',
        'education_level': '本科',
        'work_unit': '测试单位',
        'work_position': '科员',
        'address': '测试地址123号',
        'contact_phone': '13800138000',
        'id_number': '110101198503151234',
        'email': 'test@example.com',
        'year': 2024,
        'unit_filter': '测试人武部'
    }
    
    try:
        # 创建记录
        roster = militia_officer_roster_service.create_roster(test_data)
        print(f"✅ 创建成功: {roster.name} (ID: {roster.id})")
        
        # 查询记录
        all_rosters = militia_officer_roster_service.get_all_rosters()
        print(f"✅ 查询成功: 共 {len(all_rosters)} 条记录")
        
        # 获取统计信息
        stats = militia_officer_roster_service.get_statistics()
        print(f"✅ 统计成功: 总数 {stats['total_rosters']}")
        
        print("🎉 民兵干部花名册功能测试通过！")
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")

if __name__ == "__main__":
    test_militia_officer_roster()
