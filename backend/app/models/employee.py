
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from app.database import Base


class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(100), nullable=False)

    email = Column(String(150), unique=True, nullable=False)

    pod_id = Column(
        Integer,
        ForeignKey("pods.id"),
        nullable=True
    )

    is_active = Column(Boolean, default=True)
