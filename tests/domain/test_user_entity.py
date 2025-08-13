"""
用户实体测试
"""
import pytest
from datetime import datetime
from src.domain.entities.user import User


class TestUser:
    """用户实体测试类"""
    
    def test_create_user(self):
        """测试创建用户"""
        user = User(name="张三", email="zhangsan@example.com")
        
        assert user.name == "张三"
        assert user.email == "zhangsan@example.com"
        assert user.is_active is True
        assert user.id is not None
        assert user.created_at is not None
        assert user.updated_at is None
    
    def test_deactivate_user(self):
        """测试停用用户"""
        user = User(name="李四", email="lisi@example.com")
        user.deactivate()
        
        assert user.is_active is False
        assert user.updated_at is not None
    
    def test_activate_user(self):
        """测试激活用户"""
        user = User(name="王五", email="wangwu@example.com")
        user.deactivate()
        user.activate()
        
        assert user.is_active is True
        assert user.updated_at is not None
    
    def test_update_profile(self):
        """测试更新用户资料"""
        user = User(name="赵六", email="zhaoliu@example.com")
        old_updated_at = user.updated_at
        
        user.update_profile(name="赵六六", email="zhaoliu6@example.com")
        
        assert user.name == "赵六六"
        assert user.email == "zhaoliu6@example.com"
        assert user.updated_at != old_updated_at
        assert user.updated_at is not None
    
    def test_update_profile_partial(self):
        """测试部分更新用户资料"""
        user = User(name="钱七", email="qianqi@example.com")
        original_email = user.email
        
        user.update_profile(name="钱七七")
        
        assert user.name == "钱七七"
        assert user.email == original_email
        assert user.updated_at is not None
