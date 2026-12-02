from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from typing import List, Optional
from datetime import datetime
from app.database import get_db
from app.models import Attendance, Student
from app.schemas import AttendanceCreate, AttendanceResponse, AttendanceUpdate, timestamp_to_datetime
from app.utils.tombstones import log_tombstone
from app.utils.timezone import now_ist

router = APIRouter()


@router.get("/", response_model=List[AttendanceResponse])
def get_attendance(
    skip: int = 0,
    limit: int = 100,
    student_id: Optional[int] = None,
    date: Optional[int] = None,
    start_date: Optional[int] = None,
    end_date: Optional[int] = None,
    academic_year: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get attendance records with enhanced filtering"""
    query = db.query(Attendance).filter(Attendance.is_deleted == False)
    if academic_year:
        query = query.join(Student, Student.id == Attendance.student_id).filter(Student.academic_year == academic_year)

    if student_id:
        query = query.filter(Attendance.student_id == student_id)

    # Convert timestamp parameters to datetime for comparison
    if date:
        date_dt = timestamp_to_datetime(date)
        query = query.filter(func.date(Attendance.date) == func.date(date_dt))
    elif start_date and end_date:
        start_dt = timestamp_to_datetime(start_date)
        end_dt = timestamp_to_datetime(end_date)
        query = query.filter(and_(
            Attendance.date >= start_dt,
            Attendance.date <= end_dt
        ))
    elif start_date:
        start_dt = timestamp_to_datetime(start_date)
        query = query.filter(Attendance.date >= start_dt)
    elif end_date:
        end_dt = timestamp_to_datetime(end_date)
        query = query.filter(Attendance.date <= end_dt)

    attendance = query.order_by(Attendance.date.desc()).offset(skip).limit(limit).all()
    return attendance


@router.get("/{attendance_id}", response_model=AttendanceResponse)
def get_attendance_record(attendance_id: int, db: Session = Depends(get_db)):
    """Get a specific attendance record by ID"""
    attendance = db.query(Attendance).filter(Attendance.id == attendance_id).first()
    if not attendance:
        raise HTTPException(status_code=404, detail="Attendance record not found")
    return attendance


@router.post("/", response_model=AttendanceResponse, status_code=status.HTTP_201_CREATED)
def create_attendance(attendance: AttendanceCreate, db: Session = Depends(get_db)):
    """Create a new attendance record"""
    # Convert timestamp to datetime for date field
    attendance_data = attendance.model_dump(exclude={"device_id"})
    attendance_data["date"] = timestamp_to_datetime(attendance.date)

    db_attendance = Attendance(
        **attendance_data,
        device_id=attendance.device_id,
        last_synced_at=now_ist()
        # created_at uses default from model
    )
    db.add(db_attendance)
    db.commit()
    db.refresh(db_attendance)
    return db_attendance


@router.post("/bulk", response_model=List[AttendanceResponse], status_code=status.HTTP_201_CREATED)
def create_bulk_attendance(
    attendance_list: List[AttendanceCreate],
    db: Session = Depends(get_db)
):
    """Create multiple attendance records at once (prevents duplicates)"""
    db_attendance_list = []

    for attendance in attendance_list:
        # Convert timestamp to datetime for date field
        attendance_data = attendance.model_dump(exclude={"device_id"})
        date_dt = timestamp_to_datetime(attendance.date)
        attendance_data["date"] = date_dt

        # Check if attendance already exists for this student on this date
        existing = db.query(Attendance).filter(
            Attendance.student_id == attendance.student_id,
            func.date(Attendance.date) == func.date(date_dt),
            Attendance.is_deleted == False
        ).first()

        if existing:
            # Update existing record instead of creating duplicate
            existing.is_present = attendance.is_present
            existing.last_synced_at = now_ist()
            if attendance.device_id:
                existing.device_id = attendance.device_id
            db_attendance_list.append(existing)
        else:
            # Create new record
            db_attendance = Attendance(
                **attendance_data,
                device_id=attendance.device_id,
                last_synced_at=now_ist()
                # created_at uses default from model
            )
            db.add(db_attendance)
            db_attendance_list.append(db_attendance)

    db.commit()

    for record in db_attendance_list:
        db.refresh(record)

    return db_attendance_list


@router.get("/by-batch/{batch_id}", response_model=List[AttendanceResponse])
def get_attendance_by_batch(
    batch_id: int,
    date: Optional[int] = None,
    start_date: Optional[int] = None,
    end_date: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """Get attendance records for a specific batch"""
    # Get students in the batch
    students = db.query(Student).filter(
        Student.batch_id == batch_id,
        Student.is_deleted == False
    ).all()

    if not students:
        return []

    student_ids = [s.id for s in students]

    query = db.query(Attendance).filter(
        Attendance.student_id.in_(student_ids),
        Attendance.is_deleted == False
    )

    # Convert timestamp parameters to datetime for comparison
    if date:
        date_dt = timestamp_to_datetime(date)
        query = query.filter(func.date(Attendance.date) == func.date(date_dt))
    elif start_date and end_date:
        start_dt = timestamp_to_datetime(start_date)
        end_dt = timestamp_to_datetime(end_date)
        query = query.filter(and_(
            Attendance.date >= start_dt,
            Attendance.date <= end_dt
        ))

    return query.order_by(Attendance.date.desc()).all()


@router.get("/check-exists/{batch_id}/{date}")
def check_attendance_exists(
    batch_id: int,
    date: int,
    db: Session = Depends(get_db)
):
    """Check if attendance has been marked for a batch on a specific date"""
    # Get students in the batch
    students = db.query(Student).filter(
        Student.batch_id == batch_id,
        Student.is_deleted == False
    ).all()

    if not students:
        return {
            "exists": False,
            "student_count": 0,
            "marked_count": 0,
            "message": "No students found in this batch"
        }

    student_ids = [s.id for s in students]
    date_dt = timestamp_to_datetime(date)

    # Count how many students have attendance marked for this date
    marked_count = db.query(Attendance).filter(
        Attendance.student_id.in_(student_ids),
        func.date(Attendance.date) == func.date(date_dt),
        Attendance.is_deleted == False
    ).count()

    return {
        "exists": marked_count > 0,
        "student_count": len(students),
        "marked_count": marked_count,
        "all_marked": marked_count == len(students),
        "message": f"Attendance marked for {marked_count} out of {len(students)} students"
    }


@router.get("/stats/summary")
def get_attendance_summary(
    student_id: Optional[int] = None,
    batch_id: Optional[int] = None,
    start_date: Optional[int] = None,
    end_date: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """Get attendance statistics"""
    query = db.query(Attendance).filter(Attendance.is_deleted == False)

    if student_id:
        query = query.filter(Attendance.student_id == student_id)
    elif batch_id:
        # Get students in batch
        students = db.query(Student).filter(
            Student.batch_id == batch_id,
            Student.is_deleted == False
        ).all()
        student_ids = [s.id for s in students]
        query = query.filter(Attendance.student_id.in_(student_ids))

    if start_date:
        query = query.filter(Attendance.date >= start_date)

    if end_date:
        query = query.filter(Attendance.date <= end_date)

    records = query.all()

    total = len(records)
    present = sum(1 for r in records if r.is_present)
    absent = total - present
    percentage = (present / total * 100) if total > 0 else 0.0

    return {
        "total_records": total,
        "present": present,
        "absent": absent,
        "attendance_percentage": round(percentage, 2)
    }


@router.put("/{attendance_id}", response_model=AttendanceResponse)
def update_attendance(attendance_id: int, data: AttendanceUpdate, db: Session = Depends(get_db)):
    """Correct a present/absent mark."""
    rec = db.query(Attendance).filter(Attendance.id == attendance_id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Attendance record not found")
    changes = data.model_dump(exclude_unset=True)
    if "is_deleted" in changes:
        rec.deleted_at = now_ist() if changes["is_deleted"] else None
    for key, value in changes.items():
        setattr(rec, key, value)
    rec.last_synced_at = now_ist()
    db.commit()
    db.refresh(rec)
    return rec


@router.delete("/{attendance_id}")
def delete_attendance(attendance_id: int, soft: bool = True, db: Session = Depends(get_db)):
    rec = db.query(Attendance).filter(Attendance.id == attendance_id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Attendance record not found")
    if soft:
        rec.is_deleted = True
        rec.deleted_at = now_ist()
        db.commit()
        return {"message": "Attendance record deleted"}
    log_tombstone(db, "attendance", rec.id)
    db.delete(rec)
    db.commit()
    return {"message": "Attendance record permanently deleted"}
