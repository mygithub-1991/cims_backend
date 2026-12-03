from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.database import get_db
from app.utils.tombstones import log_tombstone
from app.models import Student
from app.models import Batch, AcademicYear, FeeRecord
from app.schemas import StudentCreate, StudentUpdate, StudentResponse, StudentPromote, timestamp_to_datetime
from app.utils.academic_year import is_valid as valid_year
from app.utils.timezone import now_ist

router = APIRouter()


def _check_deletable(db: Session, student_id: int, reason: Optional[str]) -> str:
    """A student can only be deleted with a reason and when no live fee record is attached."""
    reason = (reason or "").strip()
    if not reason:
        raise HTTPException(status_code=400, detail="A reason is required to delete a student")
    if len(reason) > 500:
        raise HTTPException(status_code=400, detail="Reason is too long (max 500 characters)")
    n = db.query(FeeRecord).filter(FeeRecord.student_id == student_id, FeeRecord.is_deleted == False).count()
    if n:
        raise HTTPException(status_code=409, detail=f"Cannot delete: student has {n} fee record(s). Void them first.")
    return reason


@router.get("/", response_model=List[StudentResponse])
def get_students(
    skip: int = 0,
    limit: int = 100,
    include_deleted: bool = False,
    batch_id: int = None,
    search: str = None,
    academic_year: str = None,
    db: Session = Depends(get_db)
):
    """Get all students with optional search (and academic-year filter)"""
    query = db.query(Student)
    if academic_year:
        query = query.filter(Student.academic_year == academic_year)
    if not include_deleted:
        query = query.filter(Student.is_deleted == False)
    if batch_id:
        query = query.filter(Student.batch_id == batch_id)
    if search:
        search_pattern = f"%{search}%"
        query = query.filter(
            (Student.name.ilike(search_pattern)) |
            (Student.roll_number.ilike(search_pattern)) |
            (Student.contact_number.ilike(search_pattern))
        )
    students = query.offset(skip).limit(limit).all()
    return students


@router.get("/{student_id}", response_model=StudentResponse)
def get_student(student_id: int, db: Session = Depends(get_db)):
    """Get a specific student by ID"""
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student


@router.get("/roll/{roll_number}", response_model=StudentResponse)
def get_student_by_roll(roll_number: str, academic_year: str = None, db: Session = Depends(get_db)):
    """Get a student by roll number (in the given academic year, or the latest one)"""
    q = db.query(Student).filter(Student.roll_number == roll_number)
    if academic_year:
        q = q.filter(Student.academic_year == academic_year)
    student = q.order_by(Student.academic_year.desc()).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student


@router.post("/", response_model=StudentResponse, status_code=status.HTTP_201_CREATED)
def create_student(student: StudentCreate, db: Session = Depends(get_db)):
    """Create a new student"""
    # Roll numbers are unique within an academic year
    existing = db.query(Student).filter(
        Student.roll_number == student.roll_number,
        Student.academic_year == student.academic_year,
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Roll number already exists in this academic year")

    db_student = Student(
        **student.model_dump(exclude={"device_id"}),
        device_id=student.device_id,
        last_synced_at=now_ist()
        # created_at and updated_at use defaults from model
    )
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student


@router.put("/{student_id}", response_model=StudentResponse)
def update_student(
    student_id: int,
    student: StudentUpdate,
    db: Session = Depends(get_db)
):
    """Update a student"""
    db_student = db.query(Student).filter(Student.id == student_id).first()
    if not db_student:
        raise HTTPException(status_code=404, detail="Student not found")

    update_data = student.model_dump(exclude_unset=True)

    if update_data.get("is_deleted") and not db_student.is_deleted:
        update_data["delete_reason"] = _check_deletable(db, student_id, update_data.get("delete_reason"))
    elif update_data.get("is_deleted") is False:
        update_data["delete_reason"] = None

    # Convert timestamp fields to datetime
    if "deleted_at" in update_data and update_data["deleted_at"] is not None:
        update_data["deleted_at"] = timestamp_to_datetime(update_data["deleted_at"])
    if "updated_at" in update_data and update_data["updated_at"] is not None:
        update_data["updated_at"] = timestamp_to_datetime(update_data["updated_at"])
    else:
        update_data["updated_at"] = now_ist()

    update_data["last_synced_at"] = now_ist()

    for field, value in update_data.items():
        setattr(db_student, field, value)

    db.commit()
    db.refresh(db_student)
    return db_student


@router.delete("/{student_id}")
def delete_student(student_id: int, reason: Optional[str] = None, soft: bool = True, db: Session = Depends(get_db)):
    """Delete a student (soft delete by default). Needs a reason; refused while fee records exist."""
    db_student = db.query(Student).filter(Student.id == student_id).first()
    if not db_student:
        raise HTTPException(status_code=404, detail="Student not found")

    reason = _check_deletable(db, student_id, reason)
    if soft:
        db_student.delete_reason = reason
        db_student.is_deleted = True
        db_student.deleted_at = now_ist()
        db_student.updated_at = now_ist()
        db.commit()
        return {"message": "Student soft deleted successfully"}
    else:
        log_tombstone(db, "students", db_student.id)
        db.delete(db_student)
        db.commit()
        return {"message": "Student permanently deleted"}


@router.post("/{student_id}/restore")
def restore_student(student_id: int, db: Session = Depends(get_db)):
    """Restore a soft-deleted student"""
    db_student = db.query(Student).filter(Student.id == student_id).first()
    if not db_student:
        raise HTTPException(status_code=404, detail="Student not found")

    db_student.is_deleted = False
    db_student.deleted_at = None
    db_student.delete_reason = None
    db_student.updated_at = now_ist()
    db.commit()
    db.refresh(db_student)
    return db_student


@router.post("/{student_id}/promote", response_model=StudentResponse, status_code=status.HTTP_201_CREATED)
def promote_student(student_id: int, data: StudentPromote, db: Session = Depends(get_db)):
    """Move a student into another academic year.

    Creates a NEW student record in the target year (own batch, fees and attendance) that shares
    the person_key of the original, so it is the same student across years. The original record
    and its fee history stay untouched.
    """
    src = db.query(Student).filter(Student.id == student_id).first()
    if not src:
        raise HTTPException(status_code=404, detail="Student not found")
    if not db.query(AcademicYear).filter(AcademicYear.label == data.to_academic_year).first():
        raise HTTPException(status_code=400, detail="Unknown academic year - add it to the academic year list first")
    if data.to_academic_year == src.academic_year:
        raise HTTPException(status_code=400, detail="Student is already in this academic year")

    already = db.query(Student).filter(
        Student.person_key == src.person_key,
        Student.academic_year == data.to_academic_year,
        Student.is_deleted == False,
    ).first()
    if already:
        raise HTTPException(status_code=409, detail="Student already exists in this academic year")

    batch = db.query(Batch).filter(Batch.id == data.batch_id, Batch.is_deleted == False).first()
    if not batch or batch.academic_year != data.to_academic_year:
        raise HTTPException(status_code=400, detail="Batch must belong to the target academic year")

    roll = data.roll_number or src.roll_number
    if db.query(Student).filter(Student.roll_number == roll, Student.academic_year == data.to_academic_year).first():
        raise HTTPException(status_code=400, detail="Roll number already exists in the target academic year")

    new = Student(
        roll_number=roll,
        name=src.name,
        contact_number=src.contact_number,
        total_fees=data.total_fees,
        batch_id=data.batch_id,
        payment_mode=data.payment_mode,
        installment_type=data.installment_type,
        referred_by=data.referred_by if data.referred_by is not None else src.referred_by,
        board=data.board if data.board is not None else src.board,
        school_id=data.school_id if data.school_id is not None else src.school_id,
        academic_year=data.to_academic_year,
        person_key=src.person_key,
        device_id=data.device_id,
        last_synced_at=now_ist(),
    )
    db.add(new)
    db.commit()
    db.refresh(new)
    return new


@router.get("/{student_id}/history", response_model=List[StudentResponse])
def student_history(student_id: int, db: Session = Depends(get_db)):
    """Every academic-year record of the same student, oldest first."""
    src = db.query(Student).filter(Student.id == student_id).first()
    if not src:
        raise HTTPException(status_code=404, detail="Student not found")
    return (db.query(Student).filter(Student.person_key == src.person_key, Student.is_deleted == False)
            .order_by(Student.academic_year).all())
