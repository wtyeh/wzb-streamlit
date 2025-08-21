from datetime import date
from typing import Optional

from sqlmodel import Field, SQLModel


class Officer(SQLModel, table=True):
    """专武干部实体"""
    __tablename__ = "officers"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(description="姓名")
    photo: Optional[str] = Field(default=None, description="照片路径或base64")
    birth_date: Optional[date] = Field(default=None, description="出生年月")
    position: Optional[str] = Field(default=None, description="职务")
    contact: Optional[str] = Field(default=None, description="联系方式")
    start_date: Optional[date] = Field(default=None, description="任职时间")
    service_experience: Optional[str] = Field(default=None, description="服役经历")
    training: Optional[str] = Field(default=None, description="培训情况")
    qualification: Optional[str] = Field(default=None, description="资格认证情况")
