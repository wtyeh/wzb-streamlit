"""
数据库连接和会话管理 - 使用SQLAlchemy
"""

import os
from contextlib import contextmanager
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from .models.annual_training_roster import AnnualTrainingRoster
from .models.base import Base
from .models.college_graduate_roster import CollegeGraduateRoster
from .models.enlistment_roster import EnlistmentRoster
from .models.grassroots_armed_work_record import GrassrootsArmedWorkRecord
from .models.militia import Militia
from .models.militia_important_matter import MilitiaImportantMatter
from .models.militia_officer_roster import MilitiaOfficerRoster
from .models.militia_outing_register import MilitiaOutingRegister
from .models.militia_political_education_record import MilitiaPoliticalEducationRecord
from .models.militia_training_record import MilitiaTrainingRecord
from .models.officer import Officer
from .models.ordinary_militia_roster import OrdinaryMilitiaRoster
from .models.veteran_roster import VeteranRoster
from .models.war_readiness_supply_inventory import WarReadinessSupplyInventory


class DatabaseManager:
    """数据库管理器"""

    def __init__(self):
        # 数据库文件路径
        self.db_path = Path(__file__).parent.parent / "data" / "officers.db"
        self.db_path.parent.mkdir(exist_ok=True)

        # 创建数据库引擎
        self.engine = create_engine(
            f"sqlite:///{self.db_path}",
            poolclass=StaticPool,
            connect_args={"check_same_thread": False, "timeout": 20},
            echo=False,  # 设为True可以看到SQL语句
        )

        # 创建会话工厂
        self.SessionLocal = sessionmaker(
            autocommit=False, autoflush=False, bind=self.engine
        )

        # 创建表
        self.create_tables()

    def create_tables(self):
        """创建数据库表"""
        Base.metadata.create_all(bind=self.engine)

    @contextmanager
    def get_session(self):
        """获取数据库会话（上下文管理器）"""
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def get_session_direct(self) -> Session:
        """直接获取会话（需要手动管理）"""
        return self.SessionLocal()


# 全局数据库管理器实例
db_manager = DatabaseManager()


def init_database():
    """初始化数据库（确保表结构存在）"""
    global db_manager
    db_manager.create_tables()


def get_db_session() -> Session:
    """获取数据库会话"""
    return db_manager.get_session_direct()


def get_db_context():
    """获取数据库上下文管理器"""
    return db_manager.get_session()


def get_db():
    """获取数据库会话生成器（用于依赖注入）"""
    session = db_manager.get_session_direct()
    try:
        yield session
    finally:
        session.close()
