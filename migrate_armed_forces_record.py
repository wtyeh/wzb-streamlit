"""
武装要事记录本数据库迁移脚本
添加星期几、天气、记录人字段
"""

import sqlite3
import sys
from pathlib import Path

# 获取项目根目录
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


def migrate_armed_forces_record_table():
    """
    为武装要事记录本表添加新字段
    """
    # 数据库文件路径 - 使用绝对路径
    db_path = Path(
        "d:/wangtao/workspace/projects/chj/wzb/wzb-steamlit/data/officers.db"
    )

    # 确保数据库文件存在
    if not db_path.exists():
        print(f"❌ 数据库文件不存在: {db_path}")
        print("💡 请先运行应用以创建数据库文件")
        return False

    print(f"🔄 开始迁移武装要事记录本表...")
    print(f"📁 数据库路径: {db_path}")
    print(f"📂 数据库文件存在: {db_path.exists()}")
    print(f"📏 数据库文件大小: {db_path.stat().st_size} bytes")

    try:
        # 连接数据库
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # 检查表是否存在
        cursor.execute(
            """
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name='armed_forces_records'
        """
        )

        if not cursor.fetchone():
            print("❌ 武装要事记录本表不存在，请先运行应用初始化数据库")
            return False

        # 检查是否已经存在新字段
        cursor.execute("PRAGMA table_info(armed_forces_records)")
        columns = [column[1] for column in cursor.fetchall()]

        new_columns = ["day_of_week", "weather", "recorder"]
        existing_new_columns = [col for col in new_columns if col in columns]

        if existing_new_columns:
            print(f"✅ 字段 {existing_new_columns} 已经存在，跳过迁移")

        # 添加缺失的字段
        for column in new_columns:
            if column not in columns:
                if column == "day_of_week":
                    sql = "ALTER TABLE armed_forces_records ADD COLUMN day_of_week VARCHAR(10)"
                    description = "星期几"
                elif column == "weather":
                    sql = "ALTER TABLE armed_forces_records ADD COLUMN weather VARCHAR(100)"
                    description = "天气"
                elif column == "recorder":
                    sql = "ALTER TABLE armed_forces_records ADD COLUMN recorder VARCHAR(100)"
                    description = "记录人"

                print(f"➕ 添加字段: {column} ({description})")
                cursor.execute(sql)
                print(f"✅ 成功添加字段: {column}")

        # 提交更改
        conn.commit()

        # 验证字段是否添加成功
        cursor.execute("PRAGMA table_info(armed_forces_records)")
        final_columns = [column[1] for column in cursor.fetchall()]

        print(f"\n📋 当前表结构:")
        cursor.execute("PRAGMA table_info(armed_forces_records)")
        for column_info in cursor.fetchall():
            print(f"   - {column_info[1]} ({column_info[2]})")

        # 检查是否所有新字段都添加成功
        missing_columns = [col for col in new_columns if col not in final_columns]
        if missing_columns:
            print(f"❌ 以下字段添加失败: {missing_columns}")
            return False

        print(f"\n✅ 迁移完成！所有新字段都已成功添加")
        return True

    except Exception as e:
        print(f"❌ 迁移失败: {str(e)}")
        return False
    finally:
        if "conn" in locals():
            conn.close()


def update_existing_records():
    """
    为现有记录更新星期几字段
    """
    db_path = Path(
        "d:/wangtao/workspace/projects/chj/wzb/wzb-steamlit/data/officers.db"
    )

    print(f"\n🔄 开始更新现有记录的星期几字段...")

    try:
        # 连接数据库
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # 获取所有记录
        cursor.execute(
            """
            SELECT id, occurrence_time 
            FROM armed_forces_records 
            WHERE occurrence_time IS NOT NULL AND day_of_week IS NULL
        """
        )

        records = cursor.fetchall()

        if not records:
            print("✅ 没有需要更新的记录")
            return True

        print(f"📊 找到 {len(records)} 条需要更新的记录")

        weekdays = [
            "星期一",
            "星期二",
            "星期三",
            "星期四",
            "星期五",
            "星期六",
            "星期日",
        ]
        updated_count = 0

        for record_id, occurrence_time_str in records:
            try:
                # 解析时间字符串
                from datetime import datetime

                occurrence_time = datetime.fromisoformat(
                    occurrence_time_str.replace("Z", "+00:00")
                )

                # 计算星期几
                day_of_week = weekdays[occurrence_time.weekday()]

                # 更新记录
                cursor.execute(
                    """
                    UPDATE armed_forces_records 
                    SET day_of_week = ? 
                    WHERE id = ?
                """,
                    (day_of_week, record_id),
                )

                updated_count += 1
                print(
                    f"✅ 更新记录 ID {record_id}: {occurrence_time.strftime('%Y-%m-%d')} -> {day_of_week}"
                )

            except Exception as e:
                print(f"⚠️ 更新记录 ID {record_id} 失败: {str(e)}")
                continue

        # 提交更改
        conn.commit()

        print(f"\n✅ 成功更新 {updated_count} 条记录的星期几字段")
        return True

    except Exception as e:
        print(f"❌ 更新失败: {str(e)}")
        return False
    finally:
        if "conn" in locals():
            conn.close()


if __name__ == "__main__":
    print("🛠️ 武装要事记录本数据库迁移工具")
    print("=" * 50)
    print("📝 本工具将为武装要事记录本表添加以下字段:")
    print("   1. day_of_week (星期几)")
    print("   2. weather (天气)")
    print("   3. recorder (记录人)")
    print("=" * 50)

    try:
        # 执行迁移
        success = migrate_armed_forces_record_table()

        if success:
            # 更新现有记录
            update_existing_records()

            print("\n🎉 迁移完成！")
            print("💡 现在您可以使用新增的字段功能了")
        else:
            print("\n😞 迁移失败，请检查错误信息")

    except KeyboardInterrupt:
        print("\n⚠️ 用户中断了迁移过程")
    except Exception as e:
        print(f"\n💥 运行时发生严重错误: {str(e)}")
        import traceback

        traceback.print_exc()
