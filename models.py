from sqlalchemy import String, Date, Time, Column, Integer, Boolean
from database import Base

class Task(Base):
    __tablename__ = "tasks"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False, index=True)
    completed = Column(Boolean, default=False)
    date = Column(Date, index=True, nullable=False)
    time = Column(Time, nullable=False)
    name = Column(String, nullable=False)