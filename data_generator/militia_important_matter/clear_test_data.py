"""
清除民兵要事登记本测试数据
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from app.database import get_db_session
from app.models.militia_important_matter import MilitiaImportantMatter


def clear_test_data():
    """清除测试数据"""
    session = get_db_session()

    try:
        # 获取当前记录数
        current_count = session.query(MilitiaImportantMatter).count()
        print(f"📊 当前数据库中有 {current_count} 条记录")

        if current_count == 0:
            print("✅ 数据库中没有记录，无需清除")
            return

        # 询问用户确认
        confirm = input(
            f"❗ 确定要删除所有 {current_count} 条民兵要事登记本记录吗？(yes/no): "
        )
        if confirm.lower() not in ["yes", "y", "是"]:
            print("❌ 操作已取消")
            return

        # 删除所有记录
        deleted_count = session.query(MilitiaImportantMatter).delete()
        session.commit()

        print(f"✅ 成功删除 {deleted_count} 条记录")
        print("🔄 数据库已清空")

    except Exception as e:
        session.rollback()
        print(f"❌ 清除数据失败: {str(e)}")
        import traceback

        print(f"🔍 堆栈跟踪: {traceback.format_exc()}")
    finally:
        session.close()


if __name__ == "__main__":
    clear_test_data()
