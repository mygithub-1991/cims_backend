from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from app.database import get_db
from app.models import School, Teacher, Batch, Student, FeeRecord, Attendance, Expense, SyncLog, SyncTombstone
from app.schemas import (
    SyncRequest, SyncResponse, SyncData,
    SchoolCreate, TeacherCreate, BatchCreate, StudentCreate, FeeRecordCreate, AttendanceCreate, ExpenseCreate,
    BulkSchoolCreate, BulkTeacherCreate, BulkBatchCreate, BulkStudentCreate, BulkFeeRecordCreate, BulkAttendanceCreate, BulkExpenseCreate,
    timestamp_to_datetime
)
from app.utils.timezone import now_ist, datetime_to_timestamp

router = APIRouter()


def _ts(d: dict) -> dict:
    """Convert client epoch-ms fields in a push payload to datetimes."""
    if d.get("deleted_at") is not None:
        d["deleted_at"] = timestamp_to_datetime(d["deleted_at"])
    if d.get("cancelled_at") is not None:
        d["cancelled_at"] = timestamp_to_datetime(d["cancelled_at"])
    return d


@router.get("/ids")
def server_ids(db: Session = Depends(get_db)):
    """Every id that exists on the server, so a phone can find rows whose serverId went stale."""
    ids = lambda col: [r[0] for r in db.query(col).all()]
    return {
        "schools": ids(School.id), "teachers": ids(Teacher.id), "batches": ids(Batch.id),
        "students": ids(Student.id), "fee_records": ids(FeeRecord.id), "expenses": ids(Expense.id),
    }


@router.post("/pull", response_model=SyncResponse)
def pull_sync(sync_request: SyncRequest, db: Session = Depends(get_db)):
    """
    Pull data from server that has been updated since last sync
    Client sends their last sync timestamp, server returns all changes since then
    """
    # Convert last_sync timestamp to datetime
    last_sync = timestamp_to_datetime(sync_request.last_sync_timestamp)
    server_timestamp = datetime_to_timestamp(now_ist())

    # Fetch all data updated after last sync
    schools = db.query(School).filter(School.updated_at > last_sync).all()
    teachers = db.query(Teacher).filter(Teacher.updated_at > last_sync).all()
    batches = db.query(Batch).filter(Batch.updated_at > last_sync).all()
    students = db.query(Student).filter(Student.updated_at > last_sync).all()
    fee_records = db.query(FeeRecord).filter(FeeRecord.updated_at > last_sync).all()
    attendance = db.query(Attendance).filter(Attendance.updated_at > last_sync).all()
    expenses = db.query(Expense).filter(Expense.updated_at > last_sync).all()
    tombstones = db.query(SyncTombstone).filter(SyncTombstone.deleted_at > last_sync).all()

    sync_data = SyncData(
        schools=schools,
        teachers=teachers,
        batches=batches,
        students=students,
        fee_records=fee_records,
        attendance=attendance,
        expenses=expenses,
        tombstones=[{"entity": t.entity, "entity_id": t.entity_id} for t in tombstones],
    )

    return SyncResponse(
        success=True,
        message=f"Synced {len(schools)} schools, {len(teachers)} teachers, {len(batches)} batches, "
                f"{len(students)} students, {len(fee_records)} fee records, "
                f"{len(attendance)} attendance records, {len(expenses)} expenses",
        server_timestamp=server_timestamp,
        data=sync_data
    )


@router.post("/push/schools")
def push_schools(bulk_data: BulkSchoolCreate, db: Session = Depends(get_db)):
    """Push school data from mobile device to server"""
    created = 0
    updated = 0
    errors = []
    mapped = []   # (phone local id, row) -> returned as id mapping

    for school_data in bulk_data.schools:
        sp = db.begin_nested()  # per-row savepoint: one bad row must not abort the whole batch
        try:
            # Check if school exists by device_id or by matching unique fields
            existing = None
            if school_data.device_id:
                existing = db.query(School).filter(
                    School.device_id == school_data.device_id,
                    School.school_name == school_data.school_name
                ).first()

            if existing:
                # Update existing
                update_data = school_data.model_dump(exclude={"client_id", "device_id"})

                # Convert timestamp fields to datetime
                if "deleted_at" in update_data and update_data["deleted_at"] is not None:
                    update_data["deleted_at"] = timestamp_to_datetime(update_data["deleted_at"])
                if "updated_at" in update_data and update_data["updated_at"] is not None:
                    update_data["updated_at"] = timestamp_to_datetime(update_data["updated_at"])
                else:
                    update_data["updated_at"] = now_ist()

                update_data["last_synced_at"] = now_ist()

                for field, value in update_data.items():
                    setattr(existing, field, value)
                updated += 1
                mapped.append((school_data.client_id, existing))
            else:
                # Create new
                db_school = School(
                    **_ts(school_data.model_dump(exclude={"client_id", "device_id"})),
                    device_id=school_data.device_id,
                    last_synced_at=now_ist()
                    # created_at and updated_at use defaults from model
                )
                db.add(db_school)
                mapped.append((school_data.client_id, db_school))
                created += 1

            db.flush()
            sp.commit()
        except Exception as e:
            sp.rollback()
            errors.append({"school": school_data.school_name, "error": str(e)})

    db.commit()

    return {
        "success": True,
        "created": created,
        "updated": updated,
        "errors": errors,
        "ids": [{"client_id": c, "id": row.id} for c, row in mapped if c is not None and row.id is not None],
    }


@router.post("/push/teachers")
def push_teachers(bulk_data: BulkTeacherCreate, db: Session = Depends(get_db)):
    """Push teacher data from mobile device to server"""
    created = 0
    updated = 0
    errors = []
    mapped = []   # (phone local id, row) -> returned as id mapping

    for teacher_data in bulk_data.teachers:
        sp = db.begin_nested()  # per-row savepoint: one bad row must not abort the whole batch
        try:
            # Check if teacher exists by device_id or by matching unique fields
            existing = None
            if teacher_data.device_id:
                existing = db.query(Teacher).filter(
                    Teacher.device_id == teacher_data.device_id,
                    Teacher.name == teacher_data.name
                ).first()

            if existing:
                # Update existing
                update_data = teacher_data.model_dump(exclude={"client_id", "device_id"})

                # Convert timestamp fields to datetime
                if "date_of_joining" in update_data and update_data["date_of_joining"] is not None:
                    update_data["date_of_joining"] = timestamp_to_datetime(update_data["date_of_joining"])
                if "deleted_at" in update_data and update_data["deleted_at"] is not None:
                    update_data["deleted_at"] = timestamp_to_datetime(update_data["deleted_at"])
                if "updated_at" in update_data and update_data["updated_at"] is not None:
                    update_data["updated_at"] = timestamp_to_datetime(update_data["updated_at"])
                else:
                    update_data["updated_at"] = now_ist()

                update_data["last_synced_at"] = now_ist()

                for field, value in update_data.items():
                    setattr(existing, field, value)
                updated += 1
                mapped.append((teacher_data.client_id, existing))
            else:
                # Create new - convert date_of_joining
                teacher_dict = _ts(teacher_data.model_dump(exclude={"client_id", "device_id"}))
                teacher_dict["date_of_joining"] = timestamp_to_datetime(teacher_data.date_of_joining)

                db_teacher = Teacher(
                    **teacher_dict,
                    device_id=teacher_data.device_id,
                    last_synced_at=now_ist()
                    # created_at and updated_at use defaults from model
                )
                db.add(db_teacher)
                mapped.append((teacher_data.client_id, db_teacher))
                created += 1

            db.flush()
            sp.commit()
        except Exception as e:
            sp.rollback()
            errors.append({"teacher": teacher_data.name, "error": str(e)})

    db.commit()

    return {
        "success": True,
        "created": created,
        "updated": updated,
        "errors": errors,
        "ids": [{"client_id": c, "id": row.id} for c, row in mapped if c is not None and row.id is not None],
    }


@router.post("/push/batches")
def push_batches(bulk_data: BulkBatchCreate, db: Session = Depends(get_db)):
    """Push batch data from mobile device to server"""
    created = 0
    updated = 0
    errors = []
    mapped = []   # (phone local id, row) -> returned as id mapping

    for batch_data in bulk_data.batches:
        sp = db.begin_nested()  # per-row savepoint: one bad row must not abort the whole batch
        try:
            existing = None
            if batch_data.device_id:
                existing = db.query(Batch).filter(
                    Batch.device_id == batch_data.device_id,
                    Batch.name == batch_data.name,
                    Batch.academic_year == batch_data.academic_year,
                ).first()

            if existing:
                update_data = batch_data.model_dump(exclude={"client_id", "device_id"})

                # Convert timestamp fields to datetime
                if "deleted_at" in update_data and update_data["deleted_at"] is not None:
                    update_data["deleted_at"] = timestamp_to_datetime(update_data["deleted_at"])
                if "updated_at" in update_data and update_data["updated_at"] is not None:
                    update_data["updated_at"] = timestamp_to_datetime(update_data["updated_at"])
                else:
                    update_data["updated_at"] = now_ist()

                update_data["last_synced_at"] = now_ist()

                for field, value in update_data.items():
                    setattr(existing, field, value)
                updated += 1
                mapped.append((batch_data.client_id, existing))
            else:
                db_batch = Batch(
                    **_ts(batch_data.model_dump(exclude={"client_id", "device_id"})),
                    device_id=batch_data.device_id,
                    last_synced_at=now_ist()
                    # created_at and updated_at use defaults from model
                )
                db.add(db_batch)
                mapped.append((batch_data.client_id, db_batch))
                created += 1

            db.flush()
            sp.commit()
        except Exception as e:
            sp.rollback()
            errors.append({"batch": batch_data.name, "error": str(e)})

    db.commit()

    return {
        "success": True,
        "created": created,
        "updated": updated,
        "errors": errors,
        "ids": [{"client_id": c, "id": row.id} for c, row in mapped if c is not None and row.id is not None],
    }


@router.post("/push/students")
def push_students(bulk_data: BulkStudentCreate, db: Session = Depends(get_db)):
    """Push student data from mobile device to server"""
    created = 0
    updated = 0
    errors = []
    mapped = []   # (phone local id, row) -> returned as id mapping

    for student_data in bulk_data.students:
        sp = db.begin_nested()  # per-row savepoint: one bad row must not abort the whole batch
        try:
            # Check by roll number (unique identifier)
            existing = db.query(Student).filter(
                Student.roll_number == student_data.roll_number,
                Student.academic_year == student_data.academic_year,
            ).first()

            if existing:
                update_data = student_data.model_dump(exclude={"client_id", "device_id", "roll_number", "academic_year", "person_key"})

                # Convert timestamp fields to datetime
                if "deleted_at" in update_data and update_data["deleted_at"] is not None:
                    update_data["deleted_at"] = timestamp_to_datetime(update_data["deleted_at"])
                if update_data.get("cancelled_at") is not None:
                    update_data["cancelled_at"] = timestamp_to_datetime(update_data["cancelled_at"])
                if "updated_at" in update_data and update_data["updated_at"] is not None:
                    update_data["updated_at"] = timestamp_to_datetime(update_data["updated_at"])
                else:
                    update_data["updated_at"] = now_ist()

                update_data["last_synced_at"] = now_ist()

                for field, value in update_data.items():
                    setattr(existing, field, value)
                updated += 1
                mapped.append((student_data.client_id, existing))
            else:
                db_student = Student(
                    **_ts(student_data.model_dump(exclude={"client_id", "device_id"})),
                    device_id=student_data.device_id,
                    last_synced_at=now_ist()
                    # created_at and updated_at use defaults from model
                )
                db.add(db_student)
                mapped.append((student_data.client_id, db_student))
                created += 1

            db.flush()
            sp.commit()
        except Exception as e:
            sp.rollback()
            errors.append({"student": student_data.roll_number, "error": str(e)})

    db.commit()

    return {
        "success": True,
        "created": created,
        "updated": updated,
        "errors": errors,
        "ids": [{"client_id": c, "id": row.id} for c, row in mapped if c is not None and row.id is not None],
    }


@router.post("/push/fee-records")
def push_fee_records(bulk_data: BulkFeeRecordCreate, db: Session = Depends(get_db)):
    """Push fee record data from mobile device to server"""
    created = 0
    skipped = 0
    errors = []
    mapped = []   # (phone local id, row) -> returned as id mapping

    for fee_data in bulk_data.fee_records:
        sp = db.begin_nested()  # per-row savepoint: one bad row must not abort the whole batch
        try:
            # Check by receipt ID (unique identifier)
            existing = db.query(FeeRecord).filter(FeeRecord.receipt_id == fee_data.receipt_id).first()

            if existing:
                same = (existing.student_id == fee_data.student_id
                        and abs(existing.amount_paid - fee_data.amount_paid) < 0.005)
                if not same:
                    # A DIFFERENT payment is using this receipt number - never drop it silently
                    errors.append({"receipt_id": fee_data.receipt_id,
                                   "error": "Receipt number already used by a different payment"})
                else:
                    if fee_data.is_deleted != existing.is_deleted:
                        existing.is_deleted = fee_data.is_deleted
                        existing.deleted_at = timestamp_to_datetime(fee_data.deleted_at) if fee_data.deleted_at else None
                        existing.void_reason = fee_data.void_reason
                        existing.last_synced_at = now_ist()
                    skipped += 1
                    mapped.append((fee_data.client_id, existing))
            else:
                # Convert timestamp to datetime for date field
                fee_dict = _ts(fee_data.model_dump(exclude={"client_id", "device_id"}))
                fee_dict["date"] = timestamp_to_datetime(fee_data.date)

                db_fee = FeeRecord(
                    **fee_dict,
                    device_id=fee_data.device_id,
                    last_synced_at=now_ist()
                    # created_at uses default from model
                )
                db.add(db_fee)
                mapped.append((fee_data.client_id, db_fee))
                created += 1

            db.flush()
            sp.commit()
        except Exception as e:
            sp.rollback()
            errors.append({"receipt_id": fee_data.receipt_id, "error": str(e)})

    db.commit()

    return {
        "success": True,
        "created": created,
        "skipped": skipped,
        "errors": errors,
        "ids": [{"client_id": c, "id": row.id} for c, row in mapped if c is not None and row.id is not None],
    }


@router.post("/push/attendance")
def push_attendance(bulk_data: BulkAttendanceCreate, db: Session = Depends(get_db)):
    """Push attendance data from mobile device to server"""
    created = 0
    updated = 0
    errors = []
    mapped = []   # (phone local id, row) -> returned as id mapping

    for attendance_data in bulk_data.attendance:
        sp = db.begin_nested()  # per-row savepoint: one bad row must not abort the whole batch
        try:
            # Convert timestamp to datetime for date field
            attendance_date = timestamp_to_datetime(attendance_data.date)

            # Check for duplicate (same student, same date)
            existing = db.query(Attendance).filter(
                Attendance.student_id == attendance_data.student_id,
                Attendance.date == attendance_date
            ).first()

            if existing:
                # A corrected present/absent mark must reach the server too
                if existing.is_present != attendance_data.is_present:
                    existing.is_present = attendance_data.is_present
                    existing.last_synced_at = now_ist()
                    updated += 1
                    mapped.append((attendance_data.client_id, existing))
            else:
                attendance_dict = attendance_data.model_dump(exclude={"client_id", "device_id"})
                attendance_dict["date"] = attendance_date

                db_attendance = Attendance(
                    **attendance_dict,
                    device_id=attendance_data.device_id,
                    last_synced_at=now_ist()
                    # created_at uses default from model
                )
                db.add(db_attendance)
                mapped.append((attendance_data.client_id, db_attendance))
                created += 1

            db.flush()
            sp.commit()
        except Exception as e:
            sp.rollback()
            errors.append({"student_id": attendance_data.student_id, "error": str(e)})

    db.commit()

    return {
        "success": True,
        "created": created,
        "updated": updated,
        "errors": errors,
        "ids": [{"client_id": c, "id": row.id} for c, row in mapped if c is not None and row.id is not None],
    }


@router.post("/push/expenses")
def push_expenses(bulk_data: BulkExpenseCreate, db: Session = Depends(get_db)):
    """Push expense data from mobile device to server"""
    created = 0
    updated = 0
    errors = []
    mapped = []   # (phone local id, row) -> returned as id mapping

    for expense_data in bulk_data.expenses:
        sp = db.begin_nested()  # per-row savepoint: one bad row must not abort the whole batch
        try:
            # Match the SAME expense: by server id when the device knows it, otherwise by
            # its natural key. (Matching on device_id alone made every new expense from a
            # device overwrite the previous one.)
            existing = None
            if expense_data.id:
                existing = db.query(Expense).filter(Expense.id == expense_data.id).first()
            if existing is None and expense_data.device_id:
                existing = db.query(Expense).filter(
                    Expense.device_id == expense_data.device_id,
                    Expense.expense_date == timestamp_to_datetime(expense_data.expense_date),
                    Expense.academic_year == expense_data.academic_year,
                    Expense.amount == expense_data.amount,
                    Expense.description == expense_data.description,
                ).first()

            if existing:
                # Update existing
                for key, value in expense_data.model_dump(exclude_unset=True, exclude={"client_id", "device_id", "id"}).items():
                    # Convert expense_date if present
                    if key in ("expense_date", "deleted_at") and value is not None:
                        value = timestamp_to_datetime(value)
                    setattr(existing, key, value)
                existing.last_synced_at = now_ist()
                existing.updated_at = now_ist()
                updated += 1
                mapped.append((expense_data.client_id, existing))
            else:
                # Create new - convert expense_date
                expense_dict = _ts(expense_data.model_dump(exclude={"client_id", "device_id", "id"}))
                expense_dict["expense_date"] = timestamp_to_datetime(expense_data.expense_date)

                db_expense = Expense(
                    **expense_dict,
                    device_id=expense_data.device_id,
                    last_synced_at=now_ist()
                    # created_at and updated_at use defaults from model
                )
                db.add(db_expense)
                mapped.append((expense_data.client_id, db_expense))
                created += 1

            db.flush()
            sp.commit()
        except Exception as e:
            sp.rollback()
            errors.append({"description": getattr(expense_data, 'description', 'Unknown'), "error": str(e)})

    db.commit()

    return {
        "success": True,
        "created": created,
        "updated": updated,
        "errors": errors,
        "ids": [{"client_id": c, "id": row.id} for c, row in mapped if c is not None and row.id is not None],
    }


@router.get("/status")
def sync_status(device_id: str, db: Session = Depends(get_db)):
    """Get sync status for a device"""
    last_sync = db.query(SyncLog).filter(
        SyncLog.device_id == device_id,
        SyncLog.status == "success"
    ).order_by(SyncLog.synced_at.desc()).first()

    if last_sync:
        return {
            "device_id": device_id,
            "last_sync_time": last_sync.synced_at,
            "last_sync_entity": last_sync.entity_type
        }
    else:
        return {
            "device_id": device_id,
            "last_sync_time": None,
            "message": "No sync history found"
        }
