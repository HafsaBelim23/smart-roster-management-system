from app.database import SessionLocal
from datetime import date
from app.models import (
    Pod, Employee, Brand, Process, BrandProcess,
    Assignment, PodLead, EmployeeWeeklyOff, Holiday,
    Leave, CompOff,  EmployeePreference
)

db = SessionLocal()

try:
    # 1. CREATE PODS
    print("Checking pods...")

    pod_data = [
        ("Pod Alpha", "First operations team"),
        ("Pod Beta", "Second operations team")
    ]

    for name, description in pod_data:
        existing = db.query(Pod).filter_by(name=name).first()
        if not existing:
            db.add(Pod(name=name, description=description))

    db.commit()

    pod_alpha = db.query(Pod).filter_by(name="Pod Alpha").first()
    pod_beta = db.query(Pod).filter_by(name="Pod Beta").first()

    print("Pods ready!")

    # 2. CREATE EMPLOYEES
    print("Checking employees...")

    employee_data = [
        ("Aisha Khan", "aisha@example.com", pod_alpha.id),
        ("Rahul Sharma", "rahul@example.com", pod_alpha.id),
        ("Zoya Shaikh", "zoya@example.com", pod_alpha.id),
        ("Arjun Patel", "arjun@example.com", pod_beta.id),
        ("Sara Ahmed", "sara@example.com", pod_beta.id),
        ("Kabir Mehta", "kabir@example.com", pod_beta.id),

        # Urban Threads - Customer Support
        ("Meera Joshi", "meera@example.com", pod_alpha.id),
        ("Dev Shah", "dev@example.com", pod_alpha.id),
        ("Nisha Kapoor", "nisha@example.com", pod_alpha.id),
        ("Rohan Desai", "rohan@example.com", pod_alpha.id),

        # Urban Threads - Order Management
        ("Iqra Merchant", "iqra@example.com", pod_alpha.id),
        ("Aditya Rao", "aditya@example.com", pod_alpha.id),
        ("Sana Qureshi", "sana@example.com", pod_alpha.id),
        ("Karan Mehta", "karan@example.com", pod_alpha.id),

        # Glow Theory - Customer Support
        ("Priya Nair", "priya@example.com", pod_alpha.id),
        ("Farhan Khan", "farhan@example.com", pod_alpha.id),
        ("Ananya Iyer", "ananya@example.com", pod_alpha.id),
        ("Sameer Ali", "sameer@example.com", pod_alpha.id),

        # Glow Theory - Social Media
        ("Diya Shah", "diya@example.com", pod_alpha.id),
        ("Omar Siddiqui", "omar@example.com", pod_alpha.id),
        ("Kavya Menon", "kavya@example.com", pod_alpha.id),
        ("Rehan Ansari", "rehan@example.com", pod_alpha.id),

        # TechNova - Technical Support
        ("Neel Verma", "neel@example.com", pod_beta.id),
        ("Ayesha Khan", "ayesha@example.com", pod_beta.id),
        ("Varun Shah", "varun@example.com", pod_beta.id),
        ("Maira Patel", "maira@example.com", pod_beta.id),

        # TechNova - Order Management
        ("Ishaan Mehta", "ishaan@example.com", pod_beta.id),
        ("Zainab Sheikh", "zainab@example.com", pod_beta.id),
        ("Riya Kapoor", "riya@example.com", pod_beta.id),
        ("Aarav Desai", "aarav@example.com", pod_beta.id),
    ]

    for name, email, pod_id in employee_data:
        existing = db.query(Employee).filter_by(email=email).first()
        if not existing:
            db.add(Employee(name=name, email=email, pod_id=pod_id))

    db.commit()
    print("Employees ready!")

    # 3. ASSIGN POD LEADS
    print("Checking pod leads...")

    pod_lead_data = [
        ("Pod Alpha", "Aisha Khan"),
        ("Pod Beta", "Arjun Patel")
    ]

    for pod_name, employee_name in pod_lead_data:
        pod = db.query(Pod).filter_by(name=pod_name).first()
        employee = db.query(Employee).filter_by(name=employee_name).first()

        if not pod or not employee:
            raise ValueError(f"Pod or employee not found: {pod_name}, {employee_name}")

        existing = db.query(PodLead).filter_by(pod_id=pod.id).first()

        if not existing:
            db.add(PodLead(pod_id=pod.id, employee_id=employee.id))

    db.commit()
    print("Pod leads ready!")

    # 4. ASSIGN EMPLOYEE WEEKLY OFFS
    print("Checking employee weekly offs...")

    weekly_off_data = [
        ("Aisha Khan", 6),
        ("Rahul Sharma", 0),
        ("Zoya Shaikh", 1),
        ("Arjun Patel", 2),
        ("Sara Ahmed", 3),
        ("Kabir Mehta", 4),

        ("Meera Joshi", 0),
        ("Dev Shah", 1),
        ("Nisha Kapoor", 2),
        ("Rohan Desai", 3),

        ("Iqra Merchant", 1),
        ("Aditya Rao", 2),
        ("Sana Qureshi", 3),
        ("Karan Mehta", 4),

        ("Priya Nair", 0),
        ("Farhan Khan", 1),
        ("Ananya Iyer", 2),
        ("Sameer Ali", 3),

        ("Diya Shah", 0),
        ("Omar Siddiqui", 1),
        ("Kavya Menon", 2),
        ("Rehan Ansari", 3),

        ("Neel Verma", 0),
        ("Ayesha Khan", 1),
        ("Varun Shah", 2),
        ("Maira Patel", 3),

        ("Ishaan Mehta", 1),
        ("Zainab Sheikh", 2),
        ("Riya Kapoor", 3),
        ("Aarav Desai", 4),
    ]

    for employee_name, weekday in weekly_off_data:
        employee = db.query(Employee).filter_by(name=employee_name).first()

        if not employee:
            raise ValueError(f"Employee not found: {employee_name}")

        existing = db.query(EmployeeWeeklyOff).filter_by(
            employee_id=employee.id,
            weekday=weekday
        ).first()

        if not existing:
            db.add(EmployeeWeeklyOff(
                employee_id=employee.id,
                weekday=weekday
            ))

    db.commit()
    print("Employee weekly offs ready!")

    # 5. ADD PUBLIC HOLIDAYS
    print("Checking public holidays...")

    holiday_data = [
        (date(2027, 1, 26), "Republic Day"),
        (date(2027, 3, 10), "Sample Public Holiday"),
        (date(2027, 8, 15), "Independence Day")
    ]

    for holiday_date, holiday_name in holiday_data:
        existing = db.query(Holiday).filter_by(date=holiday_date).first()

        if not existing:
            db.add(Holiday(
                date=holiday_date,
                name=holiday_name
            ))

    db.commit()
    print("Public holidays ready!")

    print("Checking employee leaves...")

    leave_data = [
        ("aisha@example.com", date(2027, 1, 11), date(2027, 1, 13), "casual", "approved"),
        ("rahul@example.com", date(2027, 1, 18), date(2027, 1, 19), "sick", "pending"),
        ("sara@example.com", date(2027, 1, 20), date(2027, 1, 21), "casual", "rejected")
    ]

    for email, start_date, end_date, leave_type, status in leave_data:
        employee = db.query(Employee).filter_by(email=email).first()

        existing = db.query(Leave).filter_by(
            employee_id=employee.id,
            start_date=start_date,
            end_date=end_date
        ).first()

        if not existing:
            db.add(Leave(
                employee_id=employee.id,
                start_date=start_date,
                end_date=end_date,
                leave_type=leave_type,
                status=status
            ))

    db.commit()
    print("Employee leaves ready!")

        # 6. ADD EMPLOYEE COMP-OFFS
    print("Checking employee comp-offs...")

    comp_off_data = [
        ("kabir@example.com", date(2026, 12, 10), date(2027, 2, 10), None, "available"),
        ("arjun@example.com", date(2026, 12, 15), date(2027, 2, 15), None, "available"),
        ("aisha@example.com", date(2026, 11, 20), date(2027, 1, 20), date(2026, 12, 5), "used")
    ]

    for email, earned_date, expiry_date, used_date, status in comp_off_data:
        employee = db.query(Employee).filter_by(email=email).first()

        if not employee:
            raise ValueError(f"Employee not found: {email}")

        existing = db.query(CompOff).filter_by(
            employee_id=employee.id,
            earned_date=earned_date
        ).first()

        if not existing:
            db.add(CompOff(
                employee_id=employee.id,
                earned_date=earned_date,
                expiry_date=expiry_date,
                used_date=used_date,
                status=status
            ))

    db.commit()
    print("Employee comp-offs ready!")


    # 6. CREATE BRANDS
    print("Checking brands...")

    brand_data = [
        ("Urban Threads", "Fashion and lifestyle brand"),
        ("Glow Theory", "Beauty and skincare brand"),
        ("TechNova", "Technology and electronics brand")
    ]

    for name, description in brand_data:
        existing = db.query(Brand).filter_by(name=name).first()
        if not existing:
            db.add(Brand(name=name, description=description))

    db.commit()
    print("Brands ready!")

    # 7. CREATE PROCESSES
    print("Checking processes...")

    process_data = [
        ("Customer Support", "Handles customer queries"),
        ("Order Management", "Manages customer orders"),
        ("Social Media", "Manages social media activities"),
        ("Technical Support", "Handles technical issues")
    ]

    for name, description in process_data:
        existing = db.query(Process).filter_by(name=name).first()
        if not existing:
            db.add(Process(name=name, description=description))

    db.commit()
    print("Processes ready!")

    # 8. CONNECT BRANDS AND PROCESSES
    print("Checking brand-process relationships...")

    brand_process_data = [
        ("Urban Threads", "Customer Support", [0, 1, 2, 3, 4, 5], False, 2),
        ("Urban Threads", "Order Management", [0, 1, 2, 3, 4, 5], False, 1),
        ("Glow Theory", "Customer Support", [0, 1, 2, 3, 4, 5], False, 1),
        ("Glow Theory", "Social Media", [0, 1, 2, 3, 4, 5, 6], True, 1),
        ("TechNova", "Technical Support", [0, 1, 2, 3, 4, 5], False, 2),
        ("TechNova", "Order Management", [0, 1, 2, 3, 4, 5], False, 1)
    ]

    for brand_name, process_name, days, works_holidays, minimum in brand_process_data:
        brand = db.query(Brand).filter_by(name=brand_name).first()
        process = db.query(Process).filter_by(name=process_name).first()

        if not brand or not process:
            raise ValueError(f"Brand or process not found: {brand_name} - {process_name}")

        existing = db.query(BrandProcess).filter_by(
            brand_id=brand.id,
            process_id=process.id
        ).first()

        if not existing:
            db.add(BrandProcess(
                brand_id=brand.id,
                process_id=process.id,
                operating_days=days,
                works_on_public_holidays=works_holidays,
                minimum_staff=minimum
            ))

    db.commit()
    print("Brand-process relationships ready!")

    # 9. CREATE EMPLOYEE ASSIGNMENTS
    print("Checking employee assignments...")

    assignment_data = [
        ("aisha@example.com", "Urban Threads", "Customer Support"),
        ("rahul@example.com", "Urban Threads", "Customer Support"),
        ("rahul@example.com", "Urban Threads", "Order Management"),
        ("zoya@example.com", "Glow Theory", "Social Media"),
        ("arjun@example.com", "TechNova", "Technical Support"),
        ("sara@example.com", "TechNova", "Technical Support"),
        ("kabir@example.com", "TechNova", "Order Management"),
        ("aisha@example.com", "Glow Theory", "Customer Support"),

        # Urban Threads - Customer Support
        ("meera@example.com", "Urban Threads", "Customer Support"),
        ("dev@example.com", "Urban Threads", "Customer Support"),
        ("nisha@example.com", "Urban Threads", "Customer Support"),
        ("rohan@example.com", "Urban Threads", "Customer Support"),

        # Urban Threads - Order Management
        ("iqra@example.com", "Urban Threads", "Order Management"),
        ("aditya@example.com", "Urban Threads", "Order Management"),
        ("sana@example.com", "Urban Threads", "Order Management"),
        ("karan@example.com", "Urban Threads", "Order Management"),

        # Glow Theory - Customer Support
        ("priya@example.com", "Glow Theory", "Customer Support"),
        ("farhan@example.com", "Glow Theory", "Customer Support"),
        ("ananya@example.com", "Glow Theory", "Customer Support"),
        ("sameer@example.com", "Glow Theory", "Customer Support"),

        # Glow Theory - Social Media
        ("diya@example.com", "Glow Theory", "Social Media"),
        ("omar@example.com", "Glow Theory", "Social Media"),
        ("kavya@example.com", "Glow Theory", "Social Media"),
        ("rehan@example.com", "Glow Theory", "Social Media"),

        # TechNova - Technical Support
        ("neel@example.com", "TechNova", "Technical Support"),
        ("ayesha@example.com", "TechNova", "Technical Support"),
        ("varun@example.com", "TechNova", "Technical Support"),
        ("maira@example.com", "TechNova", "Technical Support"),

        # TechNova - Order Management
        ("ishaan@example.com", "TechNova", "Order Management"),
        ("zainab@example.com", "TechNova", "Order Management"),
        ("riya@example.com", "TechNova", "Order Management"),
        ("aarav@example.com", "TechNova", "Order Management"),
    ]

    for email, brand_name, process_name in assignment_data:
        employee = db.query(Employee).filter_by(email=email).first()
        brand = db.query(Brand).filter_by(name=brand_name).first()
        process = db.query(Process).filter_by(name=process_name).first()

        if not employee or not brand or not process:
            raise ValueError(f"Assignment reference not found: {email}, {brand_name}, {process_name}")

        brand_process = db.query(BrandProcess).filter_by(
            brand_id=brand.id,
            process_id=process.id
        ).first()

        if not brand_process:
            raise ValueError(f"Brand-process relationship not found: {brand_name} - {process_name}")

        existing = db.query(Assignment).filter_by(
            employee_id=employee.id,
            brand_process_id=brand_process.id
        ).first()

        if not existing:
            db.add(Assignment(
                employee_id=employee.id,
                brand_process_id=brand_process.id,
                is_active=True
            ))

    db.commit()
    print("Employee assignments ready!")

        # 10. ADD EMPLOYEE PREFERENCES
    print("Checking employee preferences...")

    preference_data = [
        ("aisha@example.com", 5, "avoid", "Prefers Saturdays off"),
        ("rahul@example.com", 6, "prefer", "Prefers working Sundays"),
        ("zoya@example.com", 4, "avoid", "Prefers Fridays off"),
        ("arjun@example.com", 0, "prefer", "Prefers working Mondays"),
        ("sara@example.com", 5, "avoid", "Prefers Saturdays off"),
        ("kabir@example.com", 1, "prefer", "Prefers working Tuesdays")
    ]

    for email, weekday, preference, reason in preference_data:
        employee = db.query(Employee).filter_by(email=email).first()

        if not employee:
            raise ValueError(f"Employee not found: {email}")

        existing = db.query(EmployeePreference).filter_by(
            employee_id=employee.id,
            weekday=weekday
        ).first()

        if not existing:
            db.add(EmployeePreference(
                employee_id=employee.id,
                weekday=weekday,
                preference=preference,
                reason=reason
            ))

    db.commit()
    print("Employee preferences ready!")

    print("All sample data created or already exists!")

except Exception as e:
    db.rollback()
    print("Error adding sample data:", e)

finally:
    db.close()
