from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date
from calendar import monthrange
from pydantic import BaseModel

from app.database import get_db
from app.models import (
    RosterEntry,
    Employee,
    BrandProcess,
    Brand,
    Process,
    Assignment,
    EmployeeWeeklyOff,
    Leave,
    Holiday,
    Pod,
    CompOff
)

class RosterEntryUpdate(BaseModel):
    employee_id: int

router = APIRouter(
    prefix="/roster",
    tags=["Roster Management"]
)

@router.get("/dashboard/stats")
def get_dashboard_stats(db: Session = Depends(get_db)):

    total_employees = db.query(func.count(Employee.id)).filter(
        Employee.is_active == True
    ).scalar()

    total_brands = db.query(func.count(Brand.id)).filter(
        Brand.is_active == True
    ).scalar()

    total_processes = db.query(func.count(Process.id)).scalar()

    total_assignments = db.query(func.count(RosterEntry.id)).filter(
        RosterEntry.status == "scheduled"
    ).scalar()

    return {
        "total_employees": total_employees,
        "total_brands": total_brands,
        "total_processes": total_processes,
        "total_assignments": total_assignments
    }

@router.get("/filters/options")
def get_filter_options(db: Session = Depends(get_db)):

    brands = db.query(Brand).filter(
        Brand.is_active == True
    ).order_by(Brand.name).all()

    processes = db.query(Process).order_by(
        Process.name
    ).all()

    employees = db.query(Employee).filter(
        Employee.is_active == True
    ).order_by(Employee.name).all()

    pods = db.query(Pod).order_by(Pod.name).all()

    return {
        "brands": [
            {"id": brand.id, "name": brand.name}
            for brand in brands
        ],
        "processes": [
            {"id": process.id, "name": process.name}
            for process in processes
        ],
        "employees": [
            {"id": employee.id, "name": employee.name}
            for employee in employees
        ],
        "pods": [
            {"id": pod.id, "name": pod.name}
            for pod in pods
        ]
    }

@router.get("/{year}/{month}")
def get_monthly_roster(
    year: int,
    month: int,
    brand_id: int = None,
    process_id: int = None,
    employee_id: int = None,
    pod_id: int = None,
    db: Session = Depends(get_db)
):

    if month < 1 or month > 12:
        raise HTTPException(
            status_code=400,
            detail="Month must be between 1 and 12"
        )

    start_date = date(year, month, 1)

    last_day = monthrange(year, month)[1]
    end_date = date(year, month, last_day)

    roster_entries = db.query(
    RosterEntry,
    Employee.name.label("employee_name"),
    Brand.name.label("brand_name"),
    Process.name.label("process_name")
).join(
    Employee,
    Employee.id == RosterEntry.employee_id
).join(
    BrandProcess,
    BrandProcess.id == RosterEntry.brand_process_id
).join(
    Brand,
    Brand.id == BrandProcess.brand_id
).join(
    Process,
    Process.id == BrandProcess.process_id
).filter(
    RosterEntry.date >= start_date,
    RosterEntry.date <= end_date,
    *(
        [BrandProcess.brand_id == brand_id]
        if brand_id is not None
        else []
    ),
    *(
        [BrandProcess.process_id == process_id]
        if process_id is not None
        else []
    ),
    *(
        [RosterEntry.employee_id == employee_id]
        if employee_id is not None
        else []
    ),
    *(
        [Employee.pod_id == pod_id]
        if pod_id is not None
        else []
    )
    ).order_by(
    RosterEntry.date,
    Employee.name
    ).all()

    return [
        {
            "id": entry.id,
            "date": entry.date,
            "employee_id": entry.employee_id,
            "employee_name": employee_name,
            "brand": brand_name,
            "process": process_name,
            "status": entry.status,
            "notes": entry.notes
        }
        for entry, employee_name, brand_name, process_name
        in roster_entries
    ]


@router.get("/entry/{entry_id}/eligible-employees")
def get_eligible_employees(
    entry_id: int,
    db: Session = Depends(get_db)
):
    entry = db.query(RosterEntry).filter(
        RosterEntry.id == entry_id
    ).first()

    if not entry:
        raise HTTPException(
            status_code=404,
            detail="Roster entry not found"
        )

    if entry.status != "scheduled":
        raise HTTPException(
            status_code=400,
            detail="Only scheduled entries can be reassigned"
        )

    target_date = entry.date

    brand_process = db.query(BrandProcess).filter(
        BrandProcess.id == entry.brand_process_id
    ).first()

    if not brand_process:
        raise HTTPException(
            status_code=404,
            detail="Brand process not found"
        )

    holiday = db.query(Holiday).filter(
        Holiday.date == target_date,
        Holiday.is_active == True
    ).first()

    if holiday and not brand_process.works_on_public_holidays:
        return []

    if target_date.weekday() not in brand_process.operating_days:
        return []

    candidates = db.query(Employee).join(
        Assignment,
        Assignment.employee_id == Employee.id
    ).filter(
        Assignment.brand_process_id == entry.brand_process_id,
        Assignment.is_active == True,
        Employee.is_active == True,
        Employee.id != entry.employee_id
    ).order_by(Employee.name).all()

    eligible = []

    for employee in candidates:

        weekly_off = db.query(EmployeeWeeklyOff).filter(
            EmployeeWeeklyOff.employee_id == employee.id,
            EmployeeWeeklyOff.weekday == target_date.weekday()
        ).first()

        if weekly_off:
            continue

        leave = db.query(Leave).filter(
            Leave.employee_id == employee.id,
            Leave.status == "approved",
            Leave.start_date <= target_date,
            Leave.end_date >= target_date
        ).first()

        if leave:
            continue

        used_comp_off = db.query(CompOff).filter(
        CompOff.employee_id == employee.id,
        CompOff.status == "used",
        CompOff.used_date == entry.date
        ).first()

        if used_comp_off:
            continue

        existing_entry = db.query(RosterEntry).filter(
            RosterEntry.employee_id == employee.id,
            RosterEntry.date == target_date,
            RosterEntry.status == "scheduled",
            RosterEntry.id != entry.id
        ).first()


        if existing_entry:
            continue

        eligible.append({
            "id": employee.id,
            "name": employee.name
        })

    return eligible

@router.patch("/entry/{entry_id}")
def update_roster_entry(
    entry_id: int,
    update: RosterEntryUpdate,
    db: Session = Depends(get_db)
):
    # Find the roster entry
    entry = db.query(RosterEntry).filter(
        RosterEntry.id == entry_id
    ).first()

    if not entry:
        raise HTTPException(
            status_code=404,
            detail="Roster entry not found"
        )

    if entry.status != "scheduled":
        raise HTTPException(
            status_code=400,
            detail="Only scheduled entries can be reassigned"
        )

    # Find the new employee
    employee = db.query(Employee).filter(
        Employee.id == update.employee_id,
        Employee.is_active == True
    ).first()

    if not employee:
        raise HTTPException(
            status_code=404,
            detail="Active employee not found"
        )

    target_date = entry.date

    # Check whether employee is assigned to this process
    assignment = db.query(Assignment).filter(
        Assignment.employee_id == employee.id,
        Assignment.brand_process_id == entry.brand_process_id,
        Assignment.is_active == True
    ).first()

    if not assignment:
        raise HTTPException(
            status_code=400,
            detail="Employee is not assigned to this brand process"
        )

    # Check weekly off
    weekly_off = db.query(EmployeeWeeklyOff).filter(
        EmployeeWeeklyOff.employee_id == employee.id,
        EmployeeWeeklyOff.weekday == target_date.weekday()
    ).first()

    if weekly_off:
        raise HTTPException(
            status_code=400,
            detail="Employee has a weekly off on this date"
        )

    # Check approved leave
    leave = db.query(Leave).filter(
        Leave.employee_id == employee.id,
        Leave.status == "approved",
        Leave.start_date <= target_date,
        Leave.end_date >= target_date
    ).first()

    if leave:
        raise HTTPException(
            status_code=400,
            detail="Employee is on approved leave"
        )

    used_comp_off = db.query(CompOff).filter(
        CompOff.employee_id == employee.id,
        CompOff.status == "used",
        CompOff.used_date == target_date
    ).first()

    if used_comp_off:
        raise HTTPException(
            status_code=400,
            detail="Employee is unavailable due to a comp-off on this date"
        )

    # Check public holiday
    holiday = db.query(Holiday).filter(
        Holiday.date == target_date,
        Holiday.is_active == True
    ).first()

    brand_process = db.query(BrandProcess).filter(
        BrandProcess.id == entry.brand_process_id
    ).first()

    if holiday and not brand_process.works_on_public_holidays:
        raise HTTPException(
            status_code=400,
            detail="This process does not operate on public holidays"
        )

    # Check process operating days
    if target_date.weekday() not in brand_process.operating_days:
        raise HTTPException(
            status_code=400,
            detail="This process does not operate on this weekday"
        )

    # Check whether employee already has another assignment that day
    existing_entry = db.query(RosterEntry).filter(
        RosterEntry.employee_id == employee.id,
        RosterEntry.date == target_date,
        RosterEntry.status == "scheduled",
        RosterEntry.id != entry.id
    ).first()

    if existing_entry:
        raise HTTPException(
            status_code=400,
            detail="Employee already has another assignment on this date"
        )

    # Update the roster entry
    entry.employee_id = employee.id

    db.commit()
    db.refresh(entry)

    return {
        "message": "Roster entry updated successfully",
        "entry_id": entry.id,
        "employee_id": employee.id,
        "employee_name": employee.name,
        "date": entry.date,
        "status": entry.status
    }

