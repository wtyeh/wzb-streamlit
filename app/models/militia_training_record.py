from app.models.base import Base
from sqlalchemy import Column, Date, Float, Integer, String, Time


class MilitiaTrainingRecord(Base):
    __tablename__ = "militia_training_records"

    id = Column(Integer, primary_key=True, index=True)
    training_date = Column(Date, nullable=False)
    training_time = Column(Time)
    training_unit = Column(String)
    authorized_strength = Column(Integer)
    participants_count = Column(Integer)
    participation_rate = Column(Float)
    training_content = Column(String)
    training_location = Column(String)
    organizer = Column(String)
    remarks = Column(String)

    def __repr__(self):
        return f"<MilitiaTrainingRecord(id={self.id}, training_date='{self.training_date}', training_unit='{self.training_unit}')>"
        return f"<MilitiaTrainingRecord(id={self.id}, training_date='{self.training_date}', training_unit='{self.training_unit}')>"
