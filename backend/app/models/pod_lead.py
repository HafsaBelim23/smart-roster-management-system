
from sqlalchemy import Column, Integer, ForeignKey
from app.database import Base


class PodLead(Base):
    __tablename__ = "pod_leads"

    id = Column(Integer, primary_key=True, index=True)

    pod_id = Column(
        Integer,
        ForeignKey("pods.id"),
        unique=True,
        nullable=False
    )

    employee_id = Column(
        Integer,
        ForeignKey("employees.id"),
        unique=True,
        nullable=False
    )
