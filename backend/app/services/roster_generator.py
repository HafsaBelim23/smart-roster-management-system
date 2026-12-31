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
    Generate a monthly roster using preloaded database data.
    This reduces repeated database queries during generation.
    """

    dates = get_dates_in_month(year, month)

    if not dates:
        return 0, [], 0

    first_day = dates[0]
    last_day = dates[-1]

    # 1. Load all required data once
    employees = db.query(Employee).all()
    brand_processes = db.query(BrandProcess).all()

    assignments = db.query(Assignment).filter(
        Assignment.is_active == True
    ).all()

    weekly_offs = db.query(EmployeeWeeklyOff).all()

    approved_leaves = db.query(Leave).filter(
        Leave.status == "approved",
        Leave.start_date <= last_day,
        Leave.end_date >= first_day
    ).all()

    used_comp_offs = db.query(CompOff).filter(
        CompOff.status == "used",
        CompOff.used_date >= first_day,
        CompOff.used_date <= last_day
    ).all()

    holidays = db.query(Holiday).filter(
        Holiday.date >= first_day,
        Holiday.date <= last_day,
        Holiday.is_active == True
    ).all()

    preferences = db.query(EmployeePreference).all()

    existing_entries = db.query(RosterEntry).filter(
        RosterEntry.date >= first_day,
        RosterEntry.date <= last_day,
        RosterEntry.status == "scheduled"
    ).all()

    # 2. Build lookup dictionaries and sets
    employee_map = {
        employee.id: employee
        for employee in employees
    }

    candidates_by_process = {}

    for assignment in assignments:
        candidates_by_process.setdefault(
            assignment.brand_process_id, []
        ).append(assignment.employee_id)

    weekly_off_map = {}

    for off in weekly_offs:
        weekly_off_map.setdefault(
            off.employee_id, set()
        ).add(off.weekday)

    leave_dates_map = {}

    for leave in approved_leaves:
        current = max(leave.start_date, first_day)
        end = min(leave.end_date, last_day)

        while current <= end:
            leave_dates_map.setdefault(
                leave.employee_id, set()
            ).add(current)
            current += timedelta(days=1)

    comp_off_map = {
        (comp_off.employee_id, comp_off.used_date)
        for comp_off in used_comp_offs
    }

    holiday_dates = {
        holiday.date for holiday in holidays
    }

    preference_map = {
        (preference.employee_id, preference.weekday):
        preference.preference
        for preference in preferences
    }

    # Existing monthly workload and daily assignments
    workload_map = {}
    scheduled_employee_dates = set()
    process_date_counts = {}

    for entry in existing_entries:

        workload_map[entry.employee_id] = (
            workload_map.get(entry.employee_id, 0) + 1
        )

        scheduled_employee_dates.add(
            (entry.employee_id, entry.date)
        )

        key = (entry.brand_process_id, entry.date)

        process_date_counts[key] = (
            process_date_counts.get(key, 0) + 1
        )

    total_entries = 0
    shortages = []
    new_entries = []

    # 3. Generate roster
    for target_date in dates:

        weekday = target_date.weekday()

        for brand_process in brand_processes:

            if weekday not in brand_process.operating_days:
                continue

            if (
                target_date in holiday_dates
                and not brand_process.works_on_public_holidays
            ):
                continue

            key = (brand_process.id, target_date)

            existing_count = process_date_counts.get(key, 0)

            required = (
                brand_process.minimum_staff - existing_count
            )

            if required <= 0:
                continue

            candidate_ids = candidates_by_process.get(
                brand_process.id, []
            )

            for _ in range(required):

                available_candidates = []

                for employee_id in candidate_ids:

                    employee = employee_map.get(employee_id)

                    if not employee or not employee.is_active:
                        continue

                    if weekday in weekly_off_map.get(
                        employee_id, set()
                    ):
                        continue

                    if target_date in leave_dates_map.get(
                        employee_id, set()
                    ):
                        continue

                    if (employee_id, target_date) in comp_off_map:
                        continue

                    if (
                        employee_id, target_date
                    ) in scheduled_employee_dates:
                        continue

                    preference = preference_map.get(
                        (employee_id, weekday)
                    )

                    if preference == "prefer":
                        preference_score = 2
                    elif preference == "avoid":
                        preference_score = -2
                    else:
                        preference_score = 0

                    workload = workload_map.get(employee_id, 0)

                    available_candidates.append((
                        employee,
                        workload,
                        preference_score
                    ))

                if not available_candidates:

                    shortages.append({
                        "date": target_date,
                        "brand_process_id": brand_process.id,
                        "required": brand_process.minimum_staff,
                        "scheduled": existing_count
                    })

                    break

                # Lowest workload first, then highest preference
                available_candidates.sort(
                    key=lambda candidate: (
                        candidate[1],
                        -candidate[2],
                        candidate[0].id
                    )
                )

                selected_employee = available_candidates[0][0]

                roster_entry = RosterEntry(
                    employee_id=selected_employee.id,
                    brand_process_id=brand_process.id,
                    date=target_date,
                    status="scheduled"
                )

                new_entries.append(roster_entry)

                # Update in-memory state immediately
                workload_map[selected_employee.id] = (
                    workload_map.get(selected_employee.id, 0) + 1
                )

                scheduled_employee_dates.add(
                    (selected_employee.id, target_date)
                )

                existing_count += 1
                total_entries += 1

            process_date_counts[key] = existing_count

    # 4. Insert all new entries together
    try:
        if new_entries:
            db.add_all(new_entries)

        db.commit()

    except Exception:
        db.rollback()
        raise

    # Existing scheduled entries plus newly generated entries
    total_scheduled = len(existing_entries) + total_entries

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

