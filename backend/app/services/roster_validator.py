from datetime import date
from calendar import monthrange

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models import (
    Employee,
    RosterEntry,
    Leave,
    EmployeeWeeklyOff,
    Holiday,
    BrandProcess
)


def find_double_bookings(
    db: Session,
    year: int,
    month: int
):
    """
    Find employees assigned to multiple processes
    on the same date.
    """

    start_date = date(year, month, 1)

    last_day = monthrange(year, month)[1]
    end_date = date(year, month, last_day)

    conflicts = db.query(
        RosterEntry.date,
        Employee.id,
        Employee.name,
        func.count(RosterEntry.id).label("assignment_count")
    ).join(
        Employee,
        Employee.id == RosterEntry.employee_id
    ).filter(
        RosterEntry.date >= start_date,
        RosterEntry.date <= end_date,
        RosterEntry.status == "scheduled"
    ).group_by(
        RosterEntry.date,
        Employee.id,
        Employee.name
    ).having(
        func.count(RosterEntry.id) > 1
    ).all()

    return [
        {
            "date": conflict.date,
            "employee_id": conflict.id,
            "employee": conflict.name,
            "assignment_count": conflict.assignment_count
        }
        for conflict in conflicts
    ]

def find_leave_conflicts(
    db: Session,
    year: int,
    month: int
):
    """
    Find employees scheduled during approved leave.
    """

    start_date = date(year, month, 1)

    last_day = monthrange(year, month)[1]
    end_date = date(year, month, last_day)

    conflicts = db.query(
        RosterEntry,
        Employee.name,
        Leave.start_date,
        Leave.end_date
    ).join(
        Employee,
        Employee.id == RosterEntry.employee_id
    ).join(
        Leave,
        Leave.employee_id == Employee.id
    ).filter(
        RosterEntry.date >= start_date,
        RosterEntry.date <= end_date,
        RosterEntry.status == "scheduled",
        Leave.status == "approved",
        RosterEntry.date >= Leave.start_date,
        RosterEntry.date <= Leave.end_date
    ).all()

    return [
        {
            "date": entry.date,
            "employee": employee_name,
            "leave_start": leave_start,
            "leave_end": leave_end
        }
        for entry, employee_name, leave_start, leave_end in conflicts
    ]

def find_weekly_off_conflicts(
    db: Session,
    year: int,
    month: int
):
    """
    Find employees scheduled on their weekly off days.
    """

    start_date = date(year, month, 1)

    last_day = monthrange(year, month)[1]
    end_date = date(year, month, last_day)

    conflicts = db.query(
        RosterEntry.date,
        Employee.id,
        Employee.name,
        EmployeeWeeklyOff.weekday
    ).join(
        Employee,
        Employee.id == RosterEntry.employee_id
    ).join(
        EmployeeWeeklyOff,
        EmployeeWeeklyOff.employee_id == Employee.id
    ).filter(
        RosterEntry.date >= start_date,
        RosterEntry.date <= end_date,
        RosterEntry.status == "scheduled",
        func.extract("isodow", RosterEntry.date)
        == EmployeeWeeklyOff.weekday + 1
    ).all()

    return [
        {
            "date": conflict.date,
            "employee_id": conflict.id,
            "employee": conflict.name,
            "weekly_off_weekday": conflict.weekday
        }
        for conflict in conflicts
    ]

def find_holiday_conflicts(
    db: Session,
    year: int,
    month: int
):
    """
    Find employees scheduled on public holidays
    when their process does not operate on holidays.
    """

    start_date = date(year, month, 1)

    last_day = monthrange(year, month)[1]
    end_date = date(year, month, last_day)

    conflicts = db.query(
        RosterEntry.date,
        Employee.name,
        BrandProcess.id,
        Holiday.name.label("holiday_name")
    ).join(
        Employee,
        Employee.id == RosterEntry.employee_id
    ).join(
        BrandProcess,
        BrandProcess.id == RosterEntry.brand_process_id
    ).join(
        Holiday,
        Holiday.date == RosterEntry.date
    ).filter(
        RosterEntry.date >= start_date,
        RosterEntry.date <= end_date,
        RosterEntry.status == "scheduled",
        Holiday.is_active == True,
        BrandProcess.works_on_public_holidays == False
    ).all()

    return [
        {
            "date": conflict.date,
            "employee": conflict.name,
            "brand_process_id": conflict.id,
            "holiday": conflict.holiday_name
        }
        for conflict in conflicts
    ]

def find_staffing_shortages(
    db: Session,
    year: int,
    month: int
):
    """
    Find operating brand-processes that have
    fewer employees scheduled than required.
    """

    last_day = monthrange(year, month)[1]

    brand_processes = db.query(BrandProcess).all()

    shortages = []

    for day in range(1, last_day + 1):

        target_date = date(year, month, day)

        # Check whether this date is a public holiday
        holiday = db.query(Holiday).filter(
            Holiday.date == target_date,
            Holiday.is_active == True
        ).first()

        for brand_process in brand_processes:

            # Skip days when this process does not operate
            if target_date.weekday() not in brand_process.operating_days:
                continue

            # Skip holidays unless the process operates on them
            if holiday and not brand_process.works_on_public_holidays:
                continue

            actual_staff = db.query(RosterEntry).filter(
                RosterEntry.brand_process_id == brand_process.id,
                RosterEntry.date == target_date,
                RosterEntry.status == "scheduled"
            ).count()

            required_staff = brand_process.minimum_staff

            if actual_staff < required_staff:
                shortages.append({
                    "date": target_date,
                    "brand_process_id": brand_process.id,
                    "required_staff": required_staff,
                    "actual_staff": actual_staff
                })

    return shortages

def validate_monthly_roster(
    db: Session,
    year: int,
    month: int
):
    """
    Run all roster validations and return one report.
    """

    report = {
        "double_bookings": find_double_bookings(db, year, month),
        "leave_conflicts": find_leave_conflicts(db, year, month),
        "weekly_off_conflicts": find_weekly_off_conflicts(db, year, month),
        "holiday_conflicts": find_holiday_conflicts(db, year, month),
        "staffing_shortages": find_staffing_shortages(db, year, month)
    }

    report["total_conflicts"] = sum(
        len(conflicts)
        for conflicts in report.values()
    )

    report["is_valid"] = report["total_conflicts"] == 0

    return report

if __name__ == "__main__":

    from app.database import SessionLocal

    db = SessionLocal()

    try:
        # Test 1: Double-booking conflicts
        conflicts = find_double_bookings(
            db, 2027, 1
        )

        print("Double-booking conflicts:", len(conflicts))

        for conflict in conflicts:
            print(conflict)

        # Test 2: Approved leave conflicts
        leave_conflicts = find_leave_conflicts(
            db, 2027, 1
        )

        print("Approved leave conflicts:", len(leave_conflicts))

        for conflict in leave_conflicts:
            print(conflict)

        # Test 3: Weekly-off conflicts
        weekly_off_conflicts = find_weekly_off_conflicts(
            db, 2027, 1
        )

        print("Weekly-off conflicts:", len(weekly_off_conflicts))

        for conflict in weekly_off_conflicts:
            print(conflict)

        # Test 4: Public holiday conflicts
        holiday_conflicts = find_holiday_conflicts(
            db, 2027, 1
        )

        print("Public holiday conflicts:", len(holiday_conflicts))

        for conflict in holiday_conflicts:
            print(conflict)

            # Test 5: Minimum staffing shortages
        staffing_shortages = find_staffing_shortages(
            db, 2027, 1
        )

        print("Minimum staffing shortages:", len(staffing_shortages))

        for shortage in staffing_shortages:
            print(shortage)

            # Test 6: Complete monthly roster validation
        validation_report = validate_monthly_roster(
            db, 2027, 1
        )

        print("\nComplete Roster Validation Report:")
        print("Total conflicts:", validation_report["total_conflicts"])
        print("Roster valid:", validation_report["is_valid"])

    finally:
        db.close()
