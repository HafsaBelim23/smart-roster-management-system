from sqlalchemy import (
    Column, Integer, ForeignKey, UniqueConstraint
)
from app.database import Base


class EmployeeWeeklyOff(Base):
    __tablename__ = "employee_weekly_offs"

    __table_args__ = (
        UniqueConstraint(
            "employee_id",
            "weekday",
            name="uq_employee_weekly_off"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(
        Integer,
        ForeignKey("employees.id"),
        nullable=False
    )

    weekday = Column(Integer, nullable=False)