"""
基干民兵仓储层 - 数据访问抽象
"""

from abc import ABC, abstractmethod
from typing import List, Optional

from sqlalchemy.exc import SQLAlchemyError

from ..database import get_db_context
from ..models.militia import Militia


class MilitiaRepositoryInterface(ABC):
    """基干民兵仓储接口"""

    @abstractmethod
    def get_all(self) -> List[Militia]:
        """获取所有基干民兵"""
        pass

    @abstractmethod
    def get_by_id(self, militia_id: int) -> Optional[Militia]:
        """根据ID获取基干民兵"""
        pass

        @abstractmethod
        def get_all_political_statuses(self) -> List[str]:
            """获取所有已存在的政治面貌（去重）"""
            pass

    @abstractmethod
    def create(self, militia: Militia) -> Militia:
        """创建基干民兵"""
        pass

    @abstractmethod
    def update(self, militia: Militia) -> Militia:
        """更新基干民兵"""
        pass

    @abstractmethod
    def delete(self, militia_id: int) -> bool:
        """删除基干民兵"""
        pass

    @abstractmethod
    def delete_batch(self, militia_ids: List[int]) -> int:
        """批量删除基干民兵"""
        pass

    @abstractmethod
    def get_by_position(self, position: str) -> List[Militia]:
        """根据部职别获取基干民兵"""
        pass

    @abstractmethod
    def get_by_unit(self, unit: str) -> List[Militia]:
        """根据单位获取基干民兵"""
        pass


class SQLAlchemyMilitiaRepository(MilitiaRepositoryInterface):
    def get_all_education_levels(self) -> List[str]:
        """获取所有已有的文化程度（去重且非空）"""
        try:
            with get_db_context() as session:
                levels = (
                    session.query(Militia.education_level)
                    .distinct()
                    .filter(Militia.education_level.isnot(None))
                    .filter(Militia.education_level != "")
                    .all()
                )
                result = [l[0] for l in levels if l[0]]
                return result
        except SQLAlchemyError as e:
            print(f"获取文化程度列表失败: {e}")
            return ["全部"]

    """SQLAlchemy实现的基干民兵仓储"""

    def get_all(self) -> List[Militia]:
        """获取所有基干民兵"""
        try:
            with get_db_context() as session:
                militias = (
                    session.query(Militia).order_by(Militia.created_at.desc()).all()
                )
                # 在Session内访问所有属性并转换为字典，然后重新构建Militia对象
                result_militias = []
                for militia in militias:
                    # 在Session内访问所有属性
                    militia_data = {
                        "id": militia.id,
                        "name": militia.name,
                        "photo": militia.photo,
                        "birth_date": militia.birth_date,
                        "id_number": militia.id_number,
                        "gender": militia.gender,
                        "political_status": militia.political_status,
                        "education_level": militia.education_level,
                        "is_veteran": militia.is_veteran,
                        "has_military_training": militia.has_military_training,
                        "is_professional_match": militia.is_professional_match,
                        "position": militia.position,
                        "unit": militia.unit,
                        "contact": militia.contact,
                        "address": militia.address,
                        "enlist_date": militia.enlist_date,
                        "service_years": militia.service_years,
                        "specialty": militia.specialty,
                        "training_record": militia.training_record,
                        "created_at": militia.created_at,
                        "updated_at": militia.updated_at,
                    }
                    # 创建新的Militia对象，避免Session依赖
                    new_militia = Militia(
                        **{k: v for k, v in militia_data.items() if k != "id"}
                    )
                    new_militia.id = militia_data["id"]
                    result_militias.append(new_militia)
                return result_militias
        except SQLAlchemyError as e:
            raise RuntimeError(f"获取基干民兵列表失败: {str(e)}")

    def get_all_political_statuses(self) -> List[str]:
        """获取所有已存在的政治面貌（去重且非空）"""
        try:
            with get_db_context() as session:
                statuses = (
                    session.query(Militia.political_status)
                    .distinct()
                    .filter(Militia.political_status.isnot(None))
                    .filter(Militia.political_status != "")
                    .all()
                )
                result = [s[0] for s in statuses if s[0]]
                return result
        except SQLAlchemyError as e:
            print(f"获取政治面貌列表失败: {e}")
            return ["全部"]

    def get_all_positions(self) -> List[str]:
        """获取所有已有的部职别（去重且非空）"""
        try:
            with get_db_context() as session:
                positions = (
                    session.query(Militia.position)
                    .distinct()
                    .filter(Militia.position.isnot(None))
                    .filter(Militia.position != "")
                    .all()
                )
                result = [p[0] for p in positions if p[0]]
                return result
        except SQLAlchemyError as e:
            print(f"获取部职别列表失败: {e}")
            return ["全部"]

    def get_by_id(self, militia_id: int) -> Optional[Militia]:
        """根据ID获取基干民兵"""
        try:
            with get_db_context() as session:
                militia = (
                    session.query(Militia).filter(Militia.id == militia_id).first()
                )
                if militia:
                    # 在Session内访问所有属性
                    militia_data = {
                        "id": militia.id,
                        "name": militia.name,
                        "photo": militia.photo,
                        "birth_date": militia.birth_date,
                        "id_number": militia.id_number,
                        "gender": militia.gender,
                        "political_status": militia.political_status,
                        "education_level": militia.education_level,
                        "is_veteran": militia.is_veteran,
                        "has_military_training": militia.has_military_training,
                        "is_professional_match": militia.is_professional_match,
                        "position": militia.position,
                        "unit": militia.unit,
                        "contact": militia.contact,
                        "address": militia.address,
                        "enlist_date": militia.enlist_date,
                        "service_years": militia.service_years,
                        "specialty": militia.specialty,
                        "training_record": militia.training_record,
                        "created_at": militia.created_at,
                        "updated_at": militia.updated_at,
                    }
                    # 创建新的Militia对象，避免Session依赖
                    new_militia = Militia(
                        **{k: v for k, v in militia_data.items() if k != "id"}
                    )
                    new_militia.id = militia_data["id"]
                    return new_militia
                return None
        except SQLAlchemyError as e:
            raise RuntimeError(f"获取基干民兵失败: {str(e)}")

    def create(self, militia: Militia) -> Militia:
        """创建基干民兵"""
        try:
            with get_db_context() as session:
                # 清除ID以确保是新创建
                militia.id = None
                session.add(militia)
                session.flush()  # 获取生成的ID
                session.refresh(militia)  # 刷新对象状态

                # 在Session内访问所有属性
                militia_data = {
                    "id": militia.id,
                    "name": militia.name,
                    "photo": militia.photo,
                    "birth_date": militia.birth_date,
                    "id_number": militia.id_number,
                    "gender": militia.gender,
                    "political_status": militia.political_status,
                    "education_level": militia.education_level,
                    "is_veteran": militia.is_veteran,
                    "has_military_training": militia.has_military_training,
                    "is_professional_match": militia.is_professional_match,
                    "position": militia.position,
                    "unit": militia.unit,
                    "contact": militia.contact,
                    "address": militia.address,
                    "enlist_date": militia.enlist_date,
                    "service_years": militia.service_years,
                    "specialty": militia.specialty,
                    "training_record": militia.training_record,
                    "created_at": militia.created_at,
                    "updated_at": militia.updated_at,
                }
                # 创建新的Militia对象，避免Session依赖
                new_militia = Militia(
                    **{k: v for k, v in militia_data.items() if k != "id"}
                )
                new_militia.id = militia_data["id"]
                return new_militia
        except SQLAlchemyError as e:
            raise RuntimeError(f"创建基干民兵失败: {str(e)}")

    def update(self, militia: Militia) -> Militia:
        """更新基干民兵"""
        try:
            with get_db_context() as session:
                # 确保对象在当前会话中
                existing_militia = (
                    session.query(Militia).filter(Militia.id == militia.id).first()
                )
                if not existing_militia:
                    raise ValueError(f"基干民兵 ID {militia.id} 不存在")

                # 更新字段
                existing_militia.name = militia.name
                existing_militia.photo = militia.photo
                existing_militia.birth_date = militia.birth_date
                existing_militia.id_number = militia.id_number
                existing_militia.gender = militia.gender
                existing_militia.political_status = militia.political_status
                existing_militia.education_level = militia.education_level
                existing_militia.is_veteran = militia.is_veteran
                existing_militia.has_military_training = militia.has_military_training
                existing_militia.is_professional_match = militia.is_professional_match
                existing_militia.position = militia.position
                existing_militia.unit = militia.unit
                existing_militia.contact = militia.contact
                existing_militia.address = militia.address
                existing_militia.enlist_date = militia.enlist_date
                existing_militia.service_years = militia.service_years
                existing_militia.specialty = militia.specialty
                existing_militia.training_record = militia.training_record

                session.flush()
                session.refresh(existing_militia)

                # 在Session内访问所有属性
                militia_data = {
                    "id": existing_militia.id,
                    "name": existing_militia.name,
                    "photo": existing_militia.photo,
                    "birth_date": existing_militia.birth_date,
                    "id_number": existing_militia.id_number,
                    "gender": existing_militia.gender,
                    "political_status": existing_militia.political_status,
                    "education_level": existing_militia.education_level,
                    "is_veteran": existing_militia.is_veteran,
                    "has_military_training": existing_militia.has_military_training,
                    "is_professional_match": existing_militia.is_professional_match,
                    "position": existing_militia.position,
                    "unit": existing_militia.unit,
                    "contact": existing_militia.contact,
                    "address": existing_militia.address,
                    "enlist_date": existing_militia.enlist_date,
                    "service_years": existing_militia.service_years,
                    "specialty": existing_militia.specialty,
                    "training_record": existing_militia.training_record,
                    "created_at": existing_militia.created_at,
                    "updated_at": existing_militia.updated_at,
                }
                # 创建新的Militia对象，避免Session依赖
                new_militia = Militia(
                    **{k: v for k, v in militia_data.items() if k != "id"}
                )
                new_militia.id = militia_data["id"]
                return new_militia
        except SQLAlchemyError as e:
            raise RuntimeError(f"更新基干民兵失败: {str(e)}")

    def delete(self, militia_id: int) -> bool:
        """删除基干民兵"""
        try:
            with get_db_context() as session:
                militia = (
                    session.query(Militia).filter(Militia.id == militia_id).first()
                )
                if militia:
                    session.delete(militia)
                    return True
                return False
        except SQLAlchemyError as e:
            raise RuntimeError(f"删除基干民兵失败: {str(e)}")

    def delete_batch(self, militia_ids: List[int]) -> int:
        """批量删除基干民兵"""
        try:
            with get_db_context() as session:
                deleted_count = (
                    session.query(Militia).filter(Militia.id.in_(militia_ids)).count()
                )
                session.query(Militia).filter(Militia.id.in_(militia_ids)).delete(
                    synchronize_session=False
                )
                return deleted_count
        except SQLAlchemyError as e:
            raise RuntimeError(f"批量删除基干民兵失败: {str(e)}")

    def get_by_position(self, position: str) -> List[Militia]:
        """根据部职别获取基干民兵"""
        try:
            with get_db_context() as session:
                militias = (
                    session.query(Militia).filter(Militia.position == position).all()
                )
                # 在Session内访问所有属性并转换为字典，然后重新构建Militia对象
                result_militias = []
                for militia in militias:
                    # 在Session内访问所有属性
                    militia_data = {
                        "id": militia.id,
                        "name": militia.name,
                        "photo": militia.photo,
                        "birth_date": militia.birth_date,
                        "id_number": militia.id_number,
                        "gender": militia.gender,
                        "political_status": militia.political_status,
                        "education_level": militia.education_level,
                        "is_veteran": militia.is_veteran,
                        "has_military_training": militia.has_military_training,
                        "is_professional_match": militia.is_professional_match,
                        "position": militia.position,
                        "unit": militia.unit,
                        "contact": militia.contact,
                        "address": militia.address,
                        "enlist_date": militia.enlist_date,
                        "service_years": militia.service_years,
                        "specialty": militia.specialty,
                        "training_record": militia.training_record,
                        "created_at": militia.created_at,
                        "updated_at": militia.updated_at,
                    }
                    # 创建新的Militia对象，避免Session依赖
                    new_militia = Militia(
                        **{k: v for k, v in militia_data.items() if k != "id"}
                    )
                    new_militia.id = militia_data["id"]
                    result_militias.append(new_militia)
                return result_militias
        except SQLAlchemyError as e:
            raise RuntimeError(f"根据部职别获取基干民兵失败: {str(e)}")

    def get_by_unit(self, unit: str) -> List[Militia]:
        """根据单位获取基干民兵"""
        try:
            with get_db_context() as session:
                militias = session.query(Militia).filter(Militia.unit == unit).all()
                # 在Session内访问所有属性并转换为字典，然后重新构建Militia对象
                result_militias = []
                for militia in militias:
                    # 在Session内访问所有属性
                    militia_data = {
                        "id": militia.id,
                        "name": militia.name,
                        "photo": militia.photo,
                        "birth_date": militia.birth_date,
                        "id_number": militia.id_number,
                        "gender": militia.gender,
                        "political_status": militia.political_status,
                        "education_level": militia.education_level,
                        "is_veteran": militia.is_veteran,
                        "has_military_training": militia.has_military_training,
                        "is_professional_match": militia.is_professional_match,
                        "position": militia.position,
                        "unit": militia.unit,
                        "contact": militia.contact,
                        "address": militia.address,
                        "enlist_date": militia.enlist_date,
                        "service_years": militia.service_years,
                        "specialty": militia.specialty,
                        "training_record": militia.training_record,
                        "created_at": militia.created_at,
                        "updated_at": militia.updated_at,
                    }
                    # 创建新的Militia对象，避免Session依赖
                    new_militia = Militia(
                        **{k: v for k, v in militia_data.items() if k != "id"}
                    )
                    new_militia.id = militia_data["id"]
                    result_militias.append(new_militia)
                return result_militias
        except SQLAlchemyError as e:
            raise RuntimeError(f"根据单位获取基干民兵失败: {str(e)}")


# 默认仓储实例
militia_repository = SQLAlchemyMilitiaRepository()
