"""
清理民兵政治教育记录测试数据
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from app.database import get_db_session
from app.models.militia_political_education_record import (
    MilitiaPoliticalEducationRecord,
)


def clear_test_data():
    """清理测试数据"""
    session = get_db_session()

    try:
        # 获取当前记录数
        total_count = session.query(MilitiaPoliticalEducationRecord).count()
        print(f"📊 当前数据库中有 {total_count} 条记录")

        if total_count == 0:
            print("ℹ️  数据库中没有记录，无需清理")
            return

        # 确认清理操作
        confirm = input(f"⚠️  确定要删除所有 {total_count} 条记录吗？(y/N): ")

        if confirm.lower() not in ["y", "yes"]:
            print("❌ 操作已取消")
            return

        # 执行软删除（标记为已删除）
        updated_count = session.query(MilitiaPoliticalEducationRecord).update(
            {"is_deleted": True}
        )

        session.commit()
        print(f"✅ 成功标记 {updated_count} 条记录为已删除")

        # 可选：物理删除记录
        physical_delete = input("🗑️  是否要物理删除这些记录？(y/N): ")

        if physical_delete.lower() in ["y", "yes"]:
            deleted_count = session.query(MilitiaPoliticalEducationRecord).delete()
            session.commit()
            print(f"🗑️  成功物理删除 {deleted_count} 条记录")

        # 显示最终统计
        final_count = session.query(MilitiaPoliticalEducationRecord).count()
        print(f"📈 数据库中现剩余 {final_count} 条记录")

    except Exception as e:
        session.rollback()
        print(f"❌ 清理数据失败: {str(e)}")
        import traceback

        print(f"🔍 错误详情: {traceback.format_exc()}")
    finally:
        session.close()


if __name__ == "__main__":
    clear_test_data()
if __name__ == "__main__":
    clear_test_data()
