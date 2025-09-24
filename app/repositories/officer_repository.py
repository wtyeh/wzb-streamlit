"""
专武干部仓储层 - 数据访问抽象
"""

from abc import ABC, abstractmethod
from typing import List, Optional

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from ..database import get_db_context
from ..models.officer import Officer


class OfficerRepositoryInterface(ABC):
    """专武干部仓储接口"""

    @abstractmethod
    def get_all(self) -> List[Officer]:
        """获取所有专武干部"""
        pass

    @abstractmethod
    def get_by_id(self, officer_id: int) -> Optional[Officer]:
        """根据ID获取专武干部"""
        pass

    @abstractmethod
    def create(self, officer: Officer) -> Officer:
        """创建专武干部"""
        pass

    @abstractmethod
    def update(self, officer: Officer) -> Officer:
        """更新专武干部"""
        pass

    @abstractmethod
    def delete(self, officer_id: int) -> bool:
        """删除专武干部"""
        pass

    @abstractmethod
    def delete_batch(self, officer_ids: List[int]) -> int:
        """批量删除专武干部"""
        pass

    @abstractmethod
    def get_by_position(self, position: str) -> List[Officer]:
        """根据职务获取专武干部"""
        pass

    @abstractmethod
    def get_available_positions(self) -> List[str]:
        """获取所有可用的职务（去重且非空）"""
        pass


class SQLAlchemyOfficerRepository(OfficerRepositoryInterface):
    def get_available_positions(self) -> List[str]:
        """获取所有可用的职务（去重且非空）"""
        try:
            with get_db_context() as session:
                positions = (
                    session.query(Officer.position)
                    .distinct()
                    .filter(Officer.position.isnot(None))
                    .filter(Officer.position != "")
                    .all()
                )
                result = [pos[0] for pos in positions if pos[0]]
                return result
        except Exception as e:
            print(f"获取可用职务列表失败: {e}")
            return ["全部"]

    """SQLAlchemy实现的专武干部仓储"""

    def get_all(self) -> List[Officer]:
        """获取所有专武干部"""
        try:
            with get_db_context() as session:
                officers = (
                    session.query(Officer).order_by(Officer.created_at.desc()).all()
                )
                # 在Session内访问所有属性并转换为字典，然后重新构建Officer对象
                result_officers = []
                for officer in officers:
                    # 在Session内访问所有属性
                    officer_data = {
                        "id": officer.id,
                        "name": officer.name,
                        "photo": officer.photo,
                        "birth_date": officer.birth_date,
                        "position": officer.position,
                        "contact": officer.contact,
                        "start_date": officer.start_date,
                        "service_experience": officer.service_experience,
                        "training": officer.training,
                        "qualification": officer.qualification,
                        "created_at": officer.created_at,
                        "updated_at": officer.updated_at,
                    }
                    # 创建新的Officer对象，避免Session依赖
                    new_officer = Officer(
                        **{k: v for k, v in officer_data.items() if k != "id"}
                    )
                    new_officer.id = officer_data["id"]
                    result_officers.append(new_officer)
                return result_officers
        except SQLAlchemyError as e:
            raise RuntimeError(f"获取专武干部列表失败: {str(e)}")

    def get_by_id(self, officer_id: int) -> Optional[Officer]:
        """根据ID获取专武干部"""
        try:
            with get_db_context() as session:
                officer = (
                    session.query(Officer).filter(Officer.id == officer_id).first()
                )
                if officer:
                    # 在Session内访问所有属性
                    officer_data = {
                        "id": officer.id,
                        "name": officer.name,
                        "photo": officer.photo,
                        "birth_date": officer.birth_date,
                        "position": officer.position,
                        "contact": officer.contact,
                        "start_date": officer.start_date,
                        "service_experience": officer.service_experience,
                        "training": officer.training,
                        "qualification": officer.qualification,
                        "created_at": officer.created_at,
                        "updated_at": officer.updated_at,
                    }
                    # 创建新的Officer对象，避免Session依赖
                    new_officer = Officer(
                        **{k: v for k, v in officer_data.items() if k != "id"}
                    )
                    new_officer.id = officer_data["id"]
                    return new_officer
                return None
        except SQLAlchemyError as e:
            raise RuntimeError(f"获取专武干部失败: {str(e)}")

    def create(self, officer: Officer) -> Officer:
        """创建专武干部"""
        try:
            with get_db_context() as session:
                # 清除ID以确保是新创建
                officer.id = None
                session.add(officer)
                session.flush()  # 获取生成的ID
                session.refresh(officer)  # 刷新对象状态

                # 在Session内访问所有属性
                officer_data = {
                    "id": officer.id,
                    "name": officer.name,
                    "photo": officer.photo,
                    "birth_date": officer.birth_date,
                    "position": officer.position,
                    "contact": officer.contact,
                    "start_date": officer.start_date,
                    "service_experience": officer.service_experience,
                    "training": officer.training,
                    "qualification": officer.qualification,
                    "created_at": officer.created_at,
                    "updated_at": officer.updated_at,
                }
                # 创建新的Officer对象，避免Session依赖
                new_officer = Officer(
                    **{k: v for k, v in officer_data.items() if k != "id"}
                )
                new_officer.id = officer_data["id"]
                return new_officer
        except SQLAlchemyError as e:
            raise RuntimeError(f"创建专武干部失败: {str(e)}")

    def update(self, officer: Officer) -> Officer:
        """更新专武干部"""
        try:
            with get_db_context() as session:
                # 确保对象在当前会话中
                existing_officer = (
                    session.query(Officer).filter(Officer.id == officer.id).first()
                )
                if not existing_officer:
                    raise ValueError(f"专武干部 ID {officer.id} 不存在")

                # 更新字段
                existing_officer.name = officer.name
                existing_officer.photo = officer.photo
                existing_officer.birth_date = officer.birth_date
                existing_officer.position = officer.position
                existing_officer.contact = officer.contact
                existing_officer.start_date = officer.start_date
                existing_officer.service_experience = officer.service_experience
                existing_officer.training = officer.training
                existing_officer.qualification = officer.qualification

                session.flush()
                session.refresh(existing_officer)

                # 在Session内访问所有属性
                officer_data = {
                    "id": existing_officer.id,
                    "name": existing_officer.name,
                    "photo": existing_officer.photo,
                    "birth_date": existing_officer.birth_date,
                    "position": existing_officer.position,
                    "contact": existing_officer.contact,
                    "start_date": existing_officer.start_date,
                    "service_experience": existing_officer.service_experience,
                    "training": existing_officer.training,
                    "qualification": existing_officer.qualification,
                    "created_at": existing_officer.created_at,
                    "updated_at": existing_officer.updated_at,
                }
                # 创建新的Officer对象，避免Session依赖
                new_officer = Officer(
                    **{k: v for k, v in officer_data.items() if k != "id"}
                )
                new_officer.id = officer_data["id"]
                return new_officer
        except SQLAlchemyError as e:
            raise RuntimeError(f"更新专武干部失败: {str(e)}")

    def delete(self, officer_id: int) -> bool:
        """删除专武干部"""
        try:
            with get_db_context() as session:
                officer = (
                    session.query(Officer).filter(Officer.id == officer_id).first()
                )
                if officer:
                    session.delete(officer)
                    return True
                return False
        except SQLAlchemyError as e:
            raise RuntimeError(f"删除专武干部失败: {str(e)}")

    def delete_batch(self, officer_ids: List[int]) -> int:
        """批量删除专武干部"""
        try:
            with get_db_context() as session:
                deleted_count = (
                    session.query(Officer).filter(Officer.id.in_(officer_ids)).count()
                )
                session.query(Officer).filter(Officer.id.in_(officer_ids)).delete(
                    synchronize_session=False
                )
                return deleted_count
        except SQLAlchemyError as e:
            raise RuntimeError(f"批量删除专武干部失败: {str(e)}")

    def get_by_position(self, position: str) -> List[Officer]:
        """根据职务获取专武干部"""
        try:
            with get_db_context() as session:
                officers = (
                    session.query(Officer).filter(Officer.position == position).all()
                )
                # 在Session内访问所有属性并转换为字典，然后重新构建Officer对象
                result_officers = []
                for officer in officers:
                    # 在Session内访问所有属性
                    officer_data = {
                        "id": officer.id,
                        "name": officer.name,
                        "photo": officer.photo,
                        "birth_date": officer.birth_date,
                        "position": officer.position,
                        "contact": officer.contact,
                        "start_date": officer.start_date,
                        "service_experience": officer.service_experience,
                        "training": officer.training,
                        "qualification": officer.qualification,
                        "created_at": officer.created_at,
                        "updated_at": officer.updated_at,
                    }
                    # 创建新的Officer对象，避免Session依赖
                    new_officer = Officer(
                        **{k: v for k, v in officer_data.items() if k != "id"}
                    )
                    new_officer.id = officer_data["id"]
                    result_officers.append(new_officer)
                return result_officers
        except SQLAlchemyError as e:
            raise RuntimeError(f"根据职务获取专武干部失败: {str(e)}")


# 默认仓储实例
officer_repository = SQLAlchemyOfficerRepository()
