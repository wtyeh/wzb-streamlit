"""
测试Session问题的修复
"""

from app.services.militia_important_matter_service import militia_important_matter_service

def test_session_fix():
    print("开始测试Session问题修复...")
    
    try:
        # 获取数据
        matters = militia_important_matter_service.get_matters_by_filters()
        print(f"✅ 成功获取到 {len(matters)} 条记录")
        
        if matters:
            matter = matters[0]
            # 测试访问各种属性
            print(f"✅ ID: {matter.id}")
            print(f"✅ 单位: {matter.unit}")
            print(f"✅ 事件: {matter.event}")
            print(f"✅ 记录日期: {matter.record_date}")
            print(f"✅ 应参加人数: {matter.planned_total}")
            print(f"✅ 实际参加人数: {matter.actual_total}")
            print(f"✅ 到位率: {matter.attendance_rate}")
            print(f"✅ 值班员: {matter.duty_officer}")
            
            print("\n✅ 所有属性访问成功，Session问题已修复！")
        else:
            print("⚠️  没有数据，需要先创建测试数据")
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_session_fix()
