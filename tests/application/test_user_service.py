"""
用户应用服务测试
"""
import pytest
import asyncio
from unittest.mock import Mock, AsyncMock
from src.application.services.user_service import UserApplicationService
from src.application.dtos.user_dto import CreateUserDTO, UpdateUserDTO
from src.domain.entities.user import User
from src.domain.repositories.user_repository import UserRepository
from src.domain.services.user_service import UserDomainService


@pytest.fixture
def mock_user_repository():
    """模拟用户仓储"""
    return AsyncMock(spec=UserRepository)


@pytest.fixture
def mock_user_domain_service():
    """模拟用户领域服务"""
    return AsyncMock(spec=UserDomainService)


@pytest.fixture
def user_application_service(mock_user_repository, mock_user_domain_service):
    """用户应用服务实例"""
    return UserApplicationService(
        user_repository=mock_user_repository,
        user_domain_service=mock_user_domain_service
    )


class TestUserApplicationService:
    """用户应用服务测试类"""
    
    @pytest.mark.asyncio
    async def test_create_user(self, user_application_service, mock_user_domain_service):
        """测试创建用户"""
        # 准备测试数据
        create_dto = CreateUserDTO(name="张三", email="zhangsan@example.com")
        expected_user = User(name="张三", email="zhangsan@example.com")
        
        # 设置Mock行为
        mock_user_domain_service.create_user.return_value = expected_user
        
        # 执行测试
        result = await user_application_service.create_user(create_dto)
        
        # 验证结果
        assert result.name == "张三"
        assert result.email == "zhangsan@example.com"
        mock_user_domain_service.create_user.assert_called_once_with("张三", "zhangsan@example.com")
    
    @pytest.mark.asyncio
    async def test_get_user_existing(self, user_application_service, mock_user_repository):
        """测试获取存在的用户"""
        # 准备测试数据
        user_id = "test-id"
        expected_user = User(id=user_id, name="李四", email="lisi@example.com")
        
        # 设置Mock行为
        mock_user_repository.find_by_id.return_value = expected_user
        
        # 执行测试
        result = await user_application_service.get_user(user_id)
        
        # 验证结果
        assert result is not None
        assert result.id == user_id
        assert result.name == "李四"
        mock_user_repository.find_by_id.assert_called_once_with(user_id)
    
    @pytest.mark.asyncio
    async def test_get_user_not_existing(self, user_application_service, mock_user_repository):
        """测试获取不存在的用户"""
        # 准备测试数据
        user_id = "non-existing-id"
        
        # 设置Mock行为
        mock_user_repository.find_by_id.return_value = None
        
        # 执行测试
        result = await user_application_service.get_user(user_id)
        
        # 验证结果
        assert result is None
        mock_user_repository.find_by_id.assert_called_once_with(user_id)
    
    @pytest.mark.asyncio
    async def test_get_all_users(self, user_application_service, mock_user_repository):
        """测试获取所有用户"""
        # 准备测试数据
        users = [
            User(name="用户1", email="user1@example.com"),
            User(name="用户2", email="user2@example.com")
        ]
        
        # 设置Mock行为
        mock_user_repository.find_all.return_value = users
        
        # 执行测试
        result = await user_application_service.get_all_users()
        
        # 验证结果
        assert len(result) == 2
        assert result[0].name == "用户1"
        assert result[1].name == "用户2"
        mock_user_repository.find_all.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_delete_user(self, user_application_service, mock_user_repository):
        """测试删除用户"""
        # 准备测试数据
        user_id = "test-id"
        
        # 设置Mock行为
        mock_user_repository.delete.return_value = True
        
        # 执行测试
        result = await user_application_service.delete_user(user_id)
        
        # 验证结果
        assert result is True
        mock_user_repository.delete.assert_called_once_with(user_id)
