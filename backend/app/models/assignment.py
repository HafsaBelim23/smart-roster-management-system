
from sqlalchemy import (
    Column,
    Integer,
    Boolean,
    ForeignKey,
    UniqueConstraint
)
from app.database import Base


class Assignment(Base):
    __tablename__ = "assignments"

    __table_args__ = (
        UniqueConstraint(
            "employee_id",
            "brand_process_id",
            name="uq_employee_brand_process"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(
        Integer,
        ForeignKey("employees.id"),
        nullable=False
    )

    brand_process_id = Column(
        Integer,
        ForeignKey("brand_processes.id"),
        nullable=False
    )

    is_active = Column(Boolean, default=True, nullable=False)
