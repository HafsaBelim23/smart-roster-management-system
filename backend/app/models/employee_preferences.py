from sqlalchemy import Column, Integer, String, ForeignKey, UniqueConstraint
from app.database import Base


class EmployeePreference(Base):
    __tablename__ = "employee_preferences"

    __table_args__ = (
        UniqueConstraint(
            "employee_id",
            "weekday",
            name="uq_employee_preference_day"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(
        Integer,
        ForeignKey("employees.id"),
        nullable=False
    )

    weekday = Column(Integer, nullable=False)

    preference = Column(
        String(20),
        nullable=False
    )

    reason = Column(String(255), nullable=True)