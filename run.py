"""
启动脚本 - 兼容PyInstaller打包
"""
import sys
import os
import asyncio
import subprocess
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

from src.infrastructure.utils.path_utils import (
    get_data_path, 
    get_config_path, 
    get_storage_path,
    ensure_directory_exists
)
from src.infrastructure.database.connection import db_manager
from src.infrastructure.config.config_manager import config_manager


async def initialize_app():
    """初始化应用程序"""
    print("正在初始化应用程序...")
    
    # 创建必要的目录
    ensure_directory_exists(get_data_path())
    ensure_directory_exists(get_storage_path())
    ensure_directory_exists(get_config_path().parent)
    
    # 初始化数据库
    print("正在初始化数据库...")
    await db_manager.initialize_database()
    
    print("应用程序初始化完成！")


def start_streamlit():
    """启动Streamlit应用"""
    port = config_manager.getint('STREAMLIT', 'port', 8501)
    host = config_manager.get('STREAMLIT', 'host', '0.0.0.0')
    
    app_file = Path(__file__).parent / "app.py"
    
    cmd = [
        sys.executable, "-m", "streamlit", "run",
        str(app_file),
        "--server.port", str(port),
        "--server.address", host,
        "--server.headless", "true",
        "--server.fileWatcherType", "none"
    ]
    
    print(f"正在启动Streamlit应用 (http://{host}:{port})")
    subprocess.run(cmd)


def main():
    """主函数"""
    try:
        # 初始化应用
        asyncio.run(initialize_app())
        
        # 启动Streamlit
        start_streamlit()
        
    except KeyboardInterrupt:
        print("\n应用程序已停止")
    except Exception as e:
        print(f"启动失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
