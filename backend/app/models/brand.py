
from sqlalchemy import Column, Integer, String, Boolean
from app.database import Base


class Brand(Base):
    __tablename__ = "brands"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(150), unique=True, nullable=False)

    description = Column(String(255), nullable=True)

    is_active = Column(Boolean, default=True)
