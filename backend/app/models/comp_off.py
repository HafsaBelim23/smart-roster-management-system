from sqlalchemy import Column, Integer, Date, String, ForeignKey
from app.database import Base


class CompOff(Base):
    __tablename__ = "comp_offs"

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(
        Integer,
        ForeignKey("employees.id"),
        nullable=False
    )

    earned_date = Column(Date, nullable=False)

    expiry_date = Column(Date, nullable=True)

    used_date = Column(Date, nullable=True)

    status = Column(
        String(20),
        default="available",
        nullable=False
    )