# pod represents an operational team.

from sqlalchemy import Column, Integer, String
from app.database import Base


class Pod(Base):
    __tablename__ = "pods"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(String(255), nullable=True)
