"""
路径工具 - 兼容PyInstaller打包
"""

import os
import sys
from pathlib import Path
from typing import Union


def get_base_path() -> Path:
    """获取基础路径，兼容PyInstaller"""
    if hasattr(sys, "_MEIPASS"):
        # PyInstaller打包后的临时目录
        return Path(sys._MEIPASS)
    else:
        # 开发环境
        return Path(__file__).parent.parent.parent.parent


def get_data_path() -> Path:
    """获取数据目录路径"""
    if hasattr(sys, "_MEIPASS"):
        # 打包后，数据目录在exe同级
        exe_dir = Path(sys.executable).parent
        return exe_dir / "data"
    else:
        # 开发环境
        return get_base_path() / "data"


def get_config_path() -> Path:
    """获取配置文件路径"""
    if hasattr(sys, "_MEIPASS"):
        # 打包后，配置文件在exe同级
        exe_dir = Path(sys.executable).parent
        return exe_dir / "config.ini"
    else:
        # 开发环境
        return get_base_path() / "config.ini"


def get_storage_path() -> Path:
    """获取存储目录路径"""
    if hasattr(sys, "_MEIPASS"):
        # 打包后，存储目录在exe同级
        exe_dir = Path(sys.executable).parent
        return exe_dir / "storage"
    else:
        # 开发环境
        return get_base_path() / "storage"


def ensure_directory_exists(path: Union[str, Path]) -> Path:
    """确保目录存在"""
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_database_path() -> Path:
    """获取数据库文件路径"""
    data_dir = ensure_directory_exists(get_data_path())
    return data_dir / "app.db"
