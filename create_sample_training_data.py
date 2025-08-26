"""
创建训练记录示例数据
"""
from datetime import date, timedelta
from app.services.training_record_service import training_record_service

def create_sample_training_data():
    """创建示例训练数据"""
    
    # 示例训练记录
    sample_records = [
        # 今天
        {
            'training_date': date.today(),
            'hour': 1,
            'unit': '一连',
            'total_personnel': 30,
            'participating_personnel': 28,
            'training_content': '队列训练',
            'training_location': '操场',
            'instructor': '张连长'
        },
        {
            'training_date': date.today(),
            'hour': 2,
            'unit': '一连',
            'total_personnel': 30,
            'participating_personnel': 30,
            'training_content': '体能训练',
            'training_location': '操场',
            'instructor': '李排长'
        },
        {
            'training_date': date.today(),
            'hour': 3,
            'unit': '二连',
            'total_personnel': 25,
            'participating_personnel': 24,
            'training_content': '射击训练',
            'training_location': '射击场',
            'instructor': '王班长'
        },
        # 昨天
        {
            'training_date': date.today() - timedelta(days=1),
            'hour': 1,
            'unit': '一连',
            'total_personnel': 30,
            'participating_personnel': 29,
            'training_content': '战术训练',
            'training_location': '训练场',
            'instructor': '张连长'
        },
        {
            'training_date': date.today() - timedelta(days=1),
            'hour': 2,
            'unit': '二连',
            'total_personnel': 25,
            'participating_personnel': 23,
            'training_content': '装备保养',
            'training_location': '武器库',
            'instructor': '赵班长'
        },
        # 前天
        {
            'training_date': date.today() - timedelta(days=2),
            'hour': 1,
            'unit': '三连',
            'total_personnel': 35,
            'participating_personnel': 32,
            'training_content': '军事理论学习',
            'training_location': '会议室',
            'instructor': '陈指导员'
        },
        {
            'training_date': date.today() - timedelta(days=2),
            'hour': 2,
            'unit': '三连',
            'total_personnel': 35,
            'participating_personnel': 35,
            'training_content': '野外拉练',
            'training_location': '山区',
            'instructor': '刘连长'
        },
        # 3天前
        {
            'training_date': date.today() - timedelta(days=3),
            'hour': 1,
            'unit': '二连',
            'total_personnel': 25,
            'participating_personnel': 25,
            'training_content': '通信训练',
            'training_location': '通信室',
            'instructor': '孙班长'
        }
    ]
    
    try:
        for record_data in sample_records:
            training_record_service.create_training_record(record_data)
        
        print("✅ 示例训练数据创建成功！")
        return True
        
    except Exception as e:
        print(f"❌ 创建示例数据失败: {str(e)}")
        return False

if __name__ == "__main__":
    create_sample_training_data()
