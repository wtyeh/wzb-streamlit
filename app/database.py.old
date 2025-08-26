"""
简化的数据库操作模块
"""
import os
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from .models.officer import Officer


class Database:
    """数据库操作类"""
    
    def __init__(self):
        # 数据库文件路径
        self.db_path = Path(__file__).parent.parent / "data" / "officers.db"
        self.db_path.parent.mkdir(exist_ok=True)
        self._init_tables()
    
    def _init_tables(self):
        """初始化数据库表"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS officers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    photo TEXT,
                    birth_date TEXT,
                    position TEXT,
                    contact TEXT,
                    start_date TEXT,
                    service_experience TEXT,
                    training TEXT,
                    qualification TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()
    
    def get_all_officers(self) -> List[Officer]:
        """获取所有专武干部"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("""
                SELECT * FROM officers ORDER BY created_at DESC
            """)
            rows = cursor.fetchall()
            
            officers = []
            for row in rows:
                officer_data = dict(row)
                # 转换日期字符串为date对象
                if officer_data.get("birth_date"):
                    officer_data["birth_date"] = datetime.fromisoformat(officer_data["birth_date"]).date()
                if officer_data.get("start_date"):
                    officer_data["start_date"] = datetime.fromisoformat(officer_data["start_date"]).date()
                
                officers.append(Officer.from_dict(officer_data))
            
            return officers
    
    def get_officer_by_id(self, officer_id: int) -> Optional[Officer]:
        """根据ID获取专武干部"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("""
                SELECT * FROM officers WHERE id = ?
            """, (officer_id,))
            row = cursor.fetchone()
            
            if row:
                officer_data = dict(row)
                # 转换日期字符串为date对象
                if officer_data.get("birth_date"):
                    officer_data["birth_date"] = datetime.fromisoformat(officer_data["birth_date"]).date()
                if officer_data.get("start_date"):
                    officer_data["start_date"] = datetime.fromisoformat(officer_data["start_date"]).date()
                
                return Officer.from_dict(officer_data)
            return None
    
    def add_officer(self, officer: Officer) -> int:
        """添加专武干部"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("""
                INSERT INTO officers (
                    name, photo, birth_date, position, contact, 
                    start_date, service_experience, training, qualification
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                officer.name,
                officer.photo,
                officer.birth_date.isoformat() if officer.birth_date else None,
                officer.position,
                officer.contact,
                officer.start_date.isoformat() if officer.start_date else None,
                officer.service_experience,
                officer.training,
                officer.qualification
            ))
            conn.commit()
            return cursor.lastrowid
    
    def update_officer(self, officer: Officer) -> bool:
        """更新专武干部信息"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("""
                UPDATE officers SET
                    name = ?, photo = ?, birth_date = ?, position = ?, contact = ?,
                    start_date = ?, service_experience = ?, training = ?, qualification = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (
                officer.name,
                officer.photo,
                officer.birth_date.isoformat() if officer.birth_date else None,
                officer.position,
                officer.contact,
                officer.start_date.isoformat() if officer.start_date else None,
                officer.service_experience,
                officer.training,
                officer.qualification,
                officer.id
            ))
            conn.commit()
            return cursor.rowcount > 0
    
    def delete_officer(self, officer_id: int) -> bool:
        """删除专武干部"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("DELETE FROM officers WHERE id = ?", (officer_id,))
            conn.commit()
            return cursor.rowcount > 0
    
    def delete_officers(self, officer_ids: List[int]) -> int:
        """批量删除专武干部"""
        with sqlite3.connect(self.db_path) as conn:
            placeholders = ",".join(["?"] * len(officer_ids))
            cursor = conn.execute(f"DELETE FROM officers WHERE id IN ({placeholders})", officer_ids)
            conn.commit()
            return cursor.rowcount


# 全局数据库实例
db = Database()


def init_database():
    """初始化数据库（确保表结构存在）"""
    global db
    db._init_tables()


def get_database() -> Database:
    """获取数据库实例"""
    return db
