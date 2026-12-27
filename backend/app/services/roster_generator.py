from app.database import SessionLocal
from datetime import date, timedelta

from sqlalchemy.orm import Session

from app.models import (
    Employee,
    BrandProcess,
    Assignment,
    EmployeeWeeklyOff,
    Holiday,
    Leave,
    CompOff,
    EmployeePreference,
    RosterEntry
)

def get_dates_in_month(year: int, month: int):
    """
    Generate all dates for a given month and year.
    """

    first_day = date(year, month, 1)

    if month == 12:
        next_month = date(year + 1, 1, 1)
    else:
        next_month = date(year, month + 1, 1)

    dates = []
    current_date = first_day

    while current_date < next_month:
        dates.append(current_date)
        current_date += timedelta(days=1)

    return dates



def is_employee_available(
    db: Session,
    employee: Employee,
    target_date: date,
    brand_process: BrandProcess,
    exclude_entry_id: int = None
):
    """
    Check whether an employee is available
    for a particular brand-process on a given date.
    """

    # 1. Employee must be active
    if not employee.is_active:
        return False, "Employee is inactive"

    # 2. Check weekly off
    weekly_off = db.query(EmployeeWeeklyOff).filter_by(
        employee_id=employee.id,
        weekday=target_date.weekday()
    ).first()

    if weekly_off:
        return False, "Employee has weekly off"

    # 3. Check approved leave
    approved_leave = db.query(Leave).filter(
        Leave.employee_id == employee.id,
        Leave.status == "approved",
        Leave.start_date <= target_date,
        Leave.end_date >= target_date
    ).first()

    if approved_leave:
        return False, "Employee is on approved leave"

    # 4. Check used comp-off on this date
    used_comp_off = db.query(CompOff).filter(
        CompOff.employee_id == employee.id,
        CompOff.status == "used",
        CompOff.used_date == target_date
    ).first()

    if used_comp_off:
        return False, "Employee is using a comp-off"

    # 5. Check public holiday
    holiday = db.query(Holiday).filter_by(
        date=target_date,
        is_active=True
    ).first()

    if holiday and not brand_process.works_on_public_holidays:
        return False, "Public holiday"

    # 6. Check process operating day
    if target_date.weekday() not in brand_process.operating_days:
        return False, "Process does not operate on this day"

    # 7. Check other scheduled assignments
    existing_query = db.query(RosterEntry).filter(
        RosterEntry.employee_id == employee.id,
        RosterEntry.date == target_date,
        RosterEntry.status == "scheduled"
    )

    if exclude_entry_id is not None:
        existing_query = existing_query.filter(
            RosterEntry.id != exclude_entry_id
        )

    existing_roster = existing_query.first()

    if existing_roster:
        return False, "Employee is already assigned on this date"

    return True, "Employee is available"


def get_preference_score(
    db: Session,
    employee: Employee,
    target_date: date
):
    """
    Calculate an employee's preference score for a date.
    """

    preference = db.query(EmployeePreference).filter_by(
        employee_id=employee.id,
        weekday=target_date.weekday()
    ).first()

    if not preference:
        return 0

    if preference.preference == "prefer":
        return 2

    if preference.preference == "avoid":
        return -2

    return 0

def get_monthly_workload(
    db: Session,
    employee: Employee,
    year: int,
    month: int
):
    """
    Count how many roster entries an employee has
    in a particular month.
    """

    start_date = date(year, month, 1)

    if month == 12:
        next_month = date(year + 1, 1, 1)
    else:
        next_month = date(year, month + 1, 1)

    workload = db.query(RosterEntry).filter(
        RosterEntry.employee_id == employee.id,
        RosterEntry.date >= start_date,
        RosterEntry.date < next_month,
        RosterEntry.status == "scheduled"
    ).count()

    return workload

def select_employee(
    db: Session,
    brand_process: BrandProcess,
    target_date: date
):
    """
    Select the best available employee for a brand-process.
    """

    # Find all active employees assigned to this process
    assignments = db.query(Assignment).filter_by(
        brand_process_id=brand_process.id,
        is_active=True
    ).all()

    candidates = []

    for assignment in assignments:

        employee = db.query(Employee).filter_by(
            id=assignment.employee_id
        ).first()

        if not employee:
            continue

        # Check employee availability
        available, reason = is_employee_available(
            db, employee, target_date, brand_process
        )

        if not available:
            continue

        # Calculate workload and preference
        workload = get_monthly_workload(
            db, employee, target_date.year, target_date.month
        )

        preference_score = get_preference_score(
            db, employee, target_date
        )

        candidates.append((
            employee,
            workload,
            preference_score
        ))

    # No available employees
    if not candidates:
        return None

    # Lowest workload first, highest preference score next
    candidates.sort(
        key=lambda candidate: (
            candidate[1],
            -candidate[2]
        )
    )

    return candidates[0][0]

def generate_monthly_roster(
    db: Session,
    year: int,
    month: int
):
    """
    Generate a monthly roster for all brand-processes.
    """

    dates = get_dates_in_month(year, month)

    brand_processes = db.query(BrandProcess).all()

    total_entries = 0
    shortages = []

    for target_date in dates:

        for brand_process in brand_processes:

                        # Skip days when this process does not operate
            if target_date.weekday() not in brand_process.operating_days:
                continue

            # Check whether this date is a public holiday
            holiday = db.query(Holiday).filter(
                Holiday.date == target_date,
                Holiday.is_active == True
            ).first()

            # Skip public holidays unless this process operates on them
            if holiday and not brand_process.works_on_public_holidays:
                continue

            # Count employees already scheduled for this process and date
            existing_count = db.query(RosterEntry).filter(
                RosterEntry.brand_process_id == brand_process.id,
                RosterEntry.date == target_date,
                RosterEntry.status == "scheduled"
            ).count()

            # Calculate how many more employees are required
            required = brand_process.minimum_staff - existing_count

            if required <= 0:
                continue

            # Select enough employees to meet minimum staffing
            for _ in range(required):

                employee = select_employee(
                    db, brand_process, target_date
                )

                if not employee:
                    shortages.append({
                        "date": target_date,
                        "brand_process_id": brand_process.id,
                        "required": brand_process.minimum_staff,
                        "scheduled": existing_count
                    })
                    break

                roster_entry = RosterEntry(
                    employee_id=employee.id,
                    brand_process_id=brand_process.id,
                    date=target_date,
                    status="scheduled"
                )

                db.add(roster_entry)
                db.flush()

                total_entries += 1
                existing_count += 1

    db.commit()

    total_scheduled = db.query(RosterEntry).filter(
        RosterEntry.date >= dates[0],
        RosterEntry.date <= dates[-1],
        RosterEntry.status == "scheduled"
    ).count()

    return total_entries, shortages, total_scheduled

if __name__ == "__main__":
    db = SessionLocal()

    try:
         # Test 2: Rahul on pending leave
        rahul = db.query(Employee).filter_by(
            email="rahul@example.com"
        ).first()

        rahul_assignment = db.query(Assignment).filter_by(
            employee_id=rahul.id
        ).first()

        rahul_process = db.query(BrandProcess).filter_by(
            id=rahul_assignment.brand_process_id
        ).first()

        result = is_employee_available(
            db, rahul, date(2027, 1, 18), rahul_process
        )

        print("Rahul:", result)        # Test 3: Public holiday restriction

        aisha = db.query(Employee).filter_by(
            email="aisha@example.com"
        ).first()

        urban_support = db.query(BrandProcess).filter_by(
            id=1
        ).first()

        result = is_employee_available(
            db, aisha, date(2027, 1, 26), urban_support
        )

        print("Urban Threads:", result)

        # Test 4: Process allowed to work on public holidays

        zoya = db.query(Employee).filter_by(
            email="zoya@example.com"
        ).first()

        social_media = db.query(BrandProcess).join(
            Assignment,
            Assignment.brand_process_id == BrandProcess.id
        ).filter(
            Assignment.employee_id == zoya.id
        ).first()

        result = is_employee_available(
            db, zoya, date(2027, 1, 31), social_media
        )

        print("Glow Theory:", result)

        # Test 5: Employee preferences

        aisha = db.query(Employee).filter_by(
            email="aisha@example.com"
        ).first()

        rahul = db.query(Employee).filter_by(
            email="rahul@example.com"
        ).first()

        # Aisha avoids Saturdays
        print(
            "Aisha Saturday:",
            get_preference_score(db, aisha, date(2027, 1, 2))
        )

        # Rahul prefers Sundays
        print(
            "Rahul Sunday:",
            get_preference_score(db, rahul, date(2027, 1, 3))
        )

        # Aisha has no preference for Mondays
        print(
            "Aisha Monday:",
            get_preference_score(db, aisha, date(2027, 1, 4))
        )

        # Test 6: Monthly workload

        aisha = db.query(Employee).filter_by(
            email="aisha@example.com"
        ).first()

        workload = get_monthly_workload(
            db, aisha, 2027, 1
        )

        print("Aisha January workload:", workload)

                # Test 7: Employee selection

        urban_support = db.query(BrandProcess).filter_by(
            id=1
        ).first()

        selected_employee = select_employee(
            db,
            urban_support,
            date(2027, 1, 2)
        )

        if selected_employee:
            print(
                "Selected employee:",
                selected_employee.name
            )
        else:
            print("No employee available")

                # Test 8: Generate January 2027 roster

        new_entries, shortages, total_scheduled = generate_monthly_roster(
            db, 2027, 1
        )

        print("New roster entries created:", new_entries)
        print("Total scheduled entries in January:", total_scheduled)
        print("Total staffing shortages:", len(shortages))

        for shortage in shortages:
            print(shortage)

    finally:
        db.close()

