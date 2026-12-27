from sqlalchemy import (
    Column, Integer, Date, String, ForeignKey,
    UniqueConstraint
)
from app.database import Base


class RosterEntry(Base):
    __tablename__ = "roster_entries"

    __table_args__ = (
        UniqueConstraint(
            "employee_id",
            "brand_process_id",
            "date",
            name="uq_employee_process_date"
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

    date = Column(Date, nullable=False)

    status = Column(
        String(30),
        default="scheduled",
        nullable=False
    )

    notes = Column(String(255), nullable=True)