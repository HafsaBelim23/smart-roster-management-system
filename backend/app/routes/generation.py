from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.roster_generator import generate_monthly_roster


router = APIRouter(
    prefix="/roster",
    tags=["Roster Generation"]
)


@router.post("/generate/{year}/{month}")
def generate_roster(
    year: int,
    month: int,
    db: Session = Depends(get_db)
):

    if month < 1 or month > 12:
        return {
            "error": "Month must be between 1 and 12"
        }

    new_entries, shortages, total_scheduled = generate_monthly_roster(
        db,
        year,
        month
    )

    return {
        "message": "Monthly roster generation completed",
        "year": year,
        "month": month,
        "new_entries_created": new_entries,
        "total_scheduled_entries": total_scheduled,
        "staffing_shortages": shortages
    }