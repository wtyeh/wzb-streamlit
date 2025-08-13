"""
依赖注入容器
"""

from typing import Any, Dict, Type, TypeVar

from ...application.services.user_service import UserApplicationService
from ...domain.repositories.user_repository import UserRepository
from ...domain.services.user_service import UserDomainService
from ..database.user_repository_impl import SqliteUserRepository

T = TypeVar("T")


class Container:
    """简单的依赖注入容器"""

    def __init__(self):
        self._services: Dict[str, Any] = {}
        self._singletons: Dict[str, Any] = {}
        self._setup_dependencies()

    def _setup_dependencies(self):
        """设置依赖关系"""
        # 注册仓储实现
        self.register(UserRepository, SqliteUserRepository, singleton=True)

        # 注册领域服务
        self.register(
            UserDomainService,
            lambda: UserDomainService(user_repository=self.get(UserRepository)),
            singleton=True,
        )

        # 注册应用服务
        self.register(
            UserApplicationService,
            lambda: UserApplicationService(
                user_repository=self.get(UserRepository),
                user_domain_service=self.get(UserDomainService),
            ),
            singleton=True,
        )

    def register(self, interface: Type[T], implementation, singleton: bool = False):
        """注册服务"""
        key = interface.__name__
        self._services[key] = {"implementation": implementation, "singleton": singleton}

    def get(self, interface: Type[T]) -> T:
        """获取服务实例"""
        key = interface.__name__
        if key not in self._services:
            raise ValueError(f"Service {key} not registered")

        service_config = self._services[key]

        if service_config["singleton"]:
            if key not in self._singletons:
                implementation = service_config["implementation"]
                if callable(implementation):
                    self._singletons[key] = implementation()
                else:
                    self._singletons[key] = implementation
            return self._singletons[key]
        else:
            implementation = service_config["implementation"]
            if callable(implementation):
                return implementation()
            else:
                return implementation


# 全局容器实例
container = Container()
