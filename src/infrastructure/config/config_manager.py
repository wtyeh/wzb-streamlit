"""
配置管理
"""
import configparser
from pathlib import Path
from typing import Optional
from ..utils.path_utils import get_config_path, ensure_directory_exists


class ConfigManager:
    """配置管理器"""
    
    def __init__(self, config_path: Optional[str] = None):
        self.config_path = Path(config_path) if config_path else get_config_path()
        self.config = configparser.ConfigParser()
        self._load_config()
    
    def _load_config(self):
        """加载配置文件"""
        if self.config_path.exists():
            self.config.read(self.config_path, encoding='utf-8')
        else:
            self._create_default_config()
    
    def _create_default_config(self):
        """创建默认配置文件"""
        # 确保配置文件所在目录存在
        ensure_directory_exists(self.config_path.parent)
        
        # 默认配置
        self.config['DATABASE'] = {
            'path': 'data/app.db',
            'echo': 'false'
        }
        
        self.config['APP'] = {
            'name': 'WZB Streamlit App',
            'version': '1.0.0',
            'debug': 'false'
        }
        
        self.config['STREAMLIT'] = {
            'port': '8501',
            'host': '0.0.0.0'
        }
        
        # 保存配置文件
        with open(self.config_path, 'w', encoding='utf-8') as f:
            self.config.write(f)
    
    def get(self, section: str, key: str, fallback: str = None) -> str:
        """获取配置值"""
        return self.config.get(section, key, fallback=fallback)
    
    def getint(self, section: str, key: str, fallback: int = None) -> int:
        """获取整数配置值"""
        return self.config.getint(section, key, fallback=fallback)
    
    def getboolean(self, section: str, key: str, fallback: bool = None) -> bool:
        """获取布尔配置值"""
        return self.config.getboolean(section, key, fallback=fallback)
    
    def set(self, section: str, key: str, value: str):
        """设置配置值"""
        if not self.config.has_section(section):
            self.config.add_section(section)
        self.config.set(section, key, value)
    
    def save(self):
        """保存配置文件"""
        with open(self.config_path, 'w', encoding='utf-8') as f:
            self.config.write(f)


# 全局配置管理器实例
config_manager = ConfigManager()
