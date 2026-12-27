
from sqlalchemy import (
    Column,
    Integer,
    Boolean,
    ForeignKey,
    UniqueConstraint,
    JSON
)
from app.database import Base


class BrandProcess(Base):
    __tablename__ = "brand_processes"

    __table_args__ = (
        UniqueConstraint(
            "brand_id",
            "process_id",
            name="uq_brand_process"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    brand_id = Column(
        Integer,
        ForeignKey("brands.id"),
        nullable=False
    )

    process_id = Column(
        Integer,
        ForeignKey("processes.id"),
        nullable=False
    )

    # Weekdays: Monday=0, Sunday=6
    operating_days = Column(
        JSON,
        nullable=False,
        default=lambda: [0, 1, 2, 3, 4, 5, 6]
    )

    works_on_public_holidays = Column(
        Boolean,
        default=False,
        nullable=False
    )

    minimum_staff = Column(
        Integer,
        default=1,
        nullable=False
    )

