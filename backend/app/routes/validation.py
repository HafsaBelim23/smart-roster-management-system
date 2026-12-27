from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.roster_validator import validate_monthly_roster


router = APIRouter(
    prefix="/roster",
    tags=["Roster Validation"]
)


@router.get("/validate/{year}/{month}")
def validate_roster(
    year: int,
    month: int,
    db: Session = Depends(get_db)
):

    if month < 1 or month > 12:
        return {
            "error": "Month must be between 1 and 12"
        }

    report = validate_monthly_roster(
        db,
        year,
        month
    )

    return report