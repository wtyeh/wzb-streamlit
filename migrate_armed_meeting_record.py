#!/usr/bin/env python3
"""
武装会议记录本数据库迁移脚本
"""

import sqlite3
from pathlib import Path


def create_armed_meeting_record_table():
    """创建武装会议记录本表"""
    # 获取数据库路径
    db_path = Path(__file__).parent / "data" / "officers.db"

    # 确保data目录存在
    db_path.parent.mkdir(exist_ok=True)

    # 连接数据库
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        # 创建武装会议记录本表
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS armed_meeting_record (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                serial_number INTEGER,
                meeting_name VARCHAR(200) NOT NULL,
                meeting_datetime DATETIME NOT NULL,
                location VARCHAR(200) NOT NULL,
                participants TEXT NOT NULL,
                host VARCHAR(100) NOT NULL,
                recorder VARCHAR(100) NOT NULL,
                main_content TEXT,
                created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """
        )

        print("✅ 成功创建武装会议记录本表")

        # 检查表是否已有数据
        cursor.execute("SELECT COUNT(*) FROM armed_meeting_record")
        count = cursor.fetchone()[0]
        print(f"📊 当前表中有 {count} 条记录")

        conn.commit()

    except Exception as e:
        print(f"❌ 创建表时发生错误: {e}")
        conn.rollback()
    finally:
        conn.close()


if __name__ == "__main__":
    create_armed_meeting_record_table()
