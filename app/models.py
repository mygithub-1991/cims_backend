from sqlalchemy import Column, Integer, String, Float, BigInteger, Boolean, ForeignKey, Text, Enum, DateTime, Date, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database import Base
from datetime import datetime
from app.utils.timezone import now_ist, IST
from app.utils.academic_year import current_academic_year, new_person_key
import enum


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    TEACHER = "teacher"
    ACCOUNTANT = "accountant"
    RECEPTION = "reception"
    PARENT = "parent"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), nullable=False, default=UserRole.RECEPTION)
    is_active = Column(Boolean, default=True, nullable=False)
    is_deleted = Column(Boolean, default=False, nullable=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=now_ist)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=now_ist, onupdate=now_ist)
    last_login_at = Column(DateTime(timezone=True), nullable=True)


class UserChild(Base):
    """Links a parent login to a child. person_key follows the child across academic years."""
    __tablename__ = "user_children"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    person_key = Column(String(36), nullable=False, index=True)
    __table_args__ = (UniqueConstraint("user_id", "person_key"),)


class Announcement(Base):
    """Notice published by admin; every parent sees it in their portal."""
    __tablename__ = "announcements"

    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    message = Column(String(2000), nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=now_ist)


class School(Base):
    __tablename__ = "schools"

    id = Column(Integer, primary_key=True, index=True)
    school_name = Column(String(255), nullable=False)
    address = Column(String(500), nullable=False)
    pincode = Column(String(20), nullable=False)
    is_deleted = Column(Boolean, default=False, nullable=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=now_ist)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=now_ist, onupdate=now_ist)

    # Mobile device tracking
    device_id = Column(String(255), nullable=True)
    last_synced_at = Column(DateTime(timezone=True), nullable=True)

    students = relationship("Student", back_populates="school")


class Teacher(Base):
    __tablename__ = "teachers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    subject = Column(String(255), nullable=False)
    contact_number = Column(String(20), nullable=False)
    salary = Column(Float, nullable=False)
    date_of_joining = Column(DateTime(timezone=True), nullable=False)
    is_deleted = Column(Boolean, default=False, nullable=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=now_ist)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=now_ist, onupdate=now_ist)

    # Mobile device tracking
    device_id = Column(String(255), nullable=True)
    last_synced_at = Column(DateTime(timezone=True), nullable=True)

    batches = relationship("Batch", back_populates="teacher")


class AcademicYear(Base):
    """Master list of academic years (April 1 - March 31), e.g. label "2026-2027"."""
    __tablename__ = "academic_years"

    id = Column(Integer, primary_key=True)
    label = Column(String(9), unique=True, nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)


class Batch(Base):
    __tablename__ = "batches"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    time = Column(String(100), nullable=False)
    teacher_id = Column(Integer, ForeignKey("teachers.id", ondelete="NO ACTION"), nullable=False)
    academic_year = Column(String(9), ForeignKey("academic_years.label"), nullable=False, default=current_academic_year, server_default="2026-2027", index=True)
    is_deleted = Column(Boolean, default=False, nullable=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=now_ist)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=now_ist, onupdate=now_ist)

    # Mobile device tracking
    device_id = Column(String(255), nullable=True)
    last_synced_at = Column(DateTime(timezone=True), nullable=True)

    teacher = relationship("Teacher", back_populates="batches")
    students = relationship("Student", back_populates="batch")


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    roll_number = Column(String(50), nullable=False, index=True)
    academic_year = Column(String(9), ForeignKey("academic_years.label"), nullable=False, default=current_academic_year, server_default="2026-2027", index=True)
    person_key = Column(String(36), nullable=False, default=new_person_key, index=True)  # same student across years
    name = Column(String(255), nullable=False)
    contact_number = Column(String(20), nullable=False)
    total_fees = Column(Float, nullable=False)
    # REMOVED: paid_fees column - now calculated dynamically from fee_records
    batch_id = Column(Integer, ForeignKey("batches.id", ondelete="NO ACTION"), nullable=False)
    payment_mode = Column(String(50), nullable=False)
    installment_type = Column(String(50), nullable=True)
    referred_by = Column(String(255), nullable=True)
    board = Column(String(100), nullable=True)
    school_id = Column(Integer, ForeignKey("schools.id", ondelete="NO ACTION"), nullable=True)
    is_deleted = Column(Boolean, default=False, nullable=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)
    delete_reason = Column(String(500), nullable=True)
    cancelled_at = Column(DateTime(timezone=True), nullable=True)   # admission cancelled (withdrawn); money kept
    cancel_reason = Column(String(500), nullable=True)
    offer_id = Column(Integer, ForeignKey("offers.id", ondelete="NO ACTION"), nullable=True)
    discount_amount = Column(Float, nullable=False, default=0.0, server_default="0")  # total_fees is already net of this
    created_at = Column(DateTime(timezone=True), nullable=False, default=now_ist)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=now_ist, onupdate=now_ist)

    # Mobile device tracking
    device_id = Column(String(255), nullable=True)
    last_synced_at = Column(DateTime(timezone=True), nullable=True)

    batch = relationship("Batch", back_populates="students")
    school = relationship("School", back_populates="students")
    fee_records = relationship("FeeRecord", back_populates="student")
    attendance_records = relationship("Attendance", back_populates="student")

    @property
    def paid_fees(self) -> float:
        """
        Calculate paid fees dynamically from fee_records.
        This is the single source of truth for paid fees.
        """
        return sum(
            record.amount_paid
            for record in self.fee_records
            if not record.is_deleted
        )


class FeeRecord(Base):
    __tablename__ = "fee_records"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="NO ACTION"), nullable=False)
    amount_paid = Column(Float, nullable=False)
    payment_method = Column(String(50), nullable=False)
    date = Column(DateTime(timezone=True), nullable=False)
    receipt_id = Column(String(50), unique=True, nullable=False, index=True)
    remarks = Column(Text, nullable=True)
    is_deleted = Column(Boolean, default=False, nullable=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)
    void_reason = Column(String(500), nullable=True)   # why a payment was voided
    created_at = Column(DateTime(timezone=True), nullable=False, default=now_ist)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=now_ist, onupdate=now_ist, index=True)

    # Mobile device tracking
    device_id = Column(String(255), nullable=True)
    last_synced_at = Column(DateTime(timezone=True), nullable=True)

    student = relationship("Student", back_populates="fee_records")


class Attendance(Base):
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="NO ACTION"), nullable=False)
    date = Column(DateTime(timezone=True), nullable=False, index=True)
    is_present = Column(Boolean, nullable=False)
    is_deleted = Column(Boolean, default=False, nullable=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=now_ist)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=now_ist, onupdate=now_ist, index=True)

    # Mobile device tracking
    device_id = Column(String(255), nullable=True)
    last_synced_at = Column(DateTime(timezone=True), nullable=True)

    student = relationship("Student", back_populates="attendance_records")


class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    category = Column(String(100), nullable=False)  # Rent, Utilities, Salary, etc.
    description = Column(Text, nullable=False)
    amount = Column(Float, nullable=False)
    expense_date = Column(DateTime(timezone=True), nullable=False, index=True)
    academic_year = Column(String(9), ForeignKey("academic_years.label"), nullable=False, default=current_academic_year, server_default="2026-2027", index=True)
    payment_method = Column(String(50), nullable=False)  # Cash, UPI, Card, etc.
    vendor_name = Column(String(255), nullable=True)
    receipt_number = Column(String(100), nullable=True)
    notes = Column(Text, nullable=True)
    is_deleted = Column(Boolean, default=False, nullable=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=now_ist)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=now_ist, onupdate=now_ist)

    # Mobile device tracking
    device_id = Column(String(255), nullable=True)
    last_synced_at = Column(DateTime(timezone=True), nullable=True)


class SyncTombstone(Base):
    """A permanently deleted row - lets devices remove it on their next pull."""
    __tablename__ = "sync_tombstones"

    id = Column(Integer, primary_key=True)
    entity = Column(String(30), nullable=False)       # students, batches, fee_records, ...
    entity_id = Column(Integer, nullable=False)
    deleted_at = Column(DateTime(timezone=True), nullable=False, default=now_ist, index=True)


class SyncLog(Base):
    """Track sync operations from mobile devices"""
    __tablename__ = "sync_logs"

    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(String(255), nullable=False, index=True)
    entity_type = Column(String(50), nullable=False)  # teacher, student, batch, etc.
    entity_id = Column(Integer, nullable=False)
    operation = Column(String(20), nullable=False)  # create, update, delete
    synced_at = Column(DateTime(timezone=True), nullable=False, default=now_ist)
    status = Column(String(20), nullable=False)  # success, failed
    error_message = Column(Text, nullable=True)


class Offer(Base):
    """Admin-managed master: a discount or perk that can be linked to an enquiry or admission."""
    __tablename__ = "offers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    offer_type = Column(String(20), nullable=False)       # percent | flat | perk
    value = Column(Float, nullable=False, default=0.0)    # % or rupees; 0 for perk
    description = Column(String(500), nullable=True)      # e.g. "Free picnic", "Sibling joins free"
    valid_from = Column(DateTime(timezone=True), nullable=True)
    valid_to = Column(DateTime(timezone=True), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    is_deleted = Column(Boolean, default=False, nullable=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=now_ist)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=now_ist, onupdate=now_ist)


class Enquiry(Base):
    __tablename__ = "enquiries"

    id = Column(Integer, primary_key=True, index=True)
    academic_year = Column(String(9), ForeignKey("academic_years.label"), nullable=False, default=current_academic_year, index=True)
    child_name = Column(String(255), nullable=False)
    parent_name = Column(String(255), nullable=True)
    contact_number = Column(String(20), nullable=False, index=True)
    class_name = Column(String(50), nullable=True)
    school_name = Column(String(255), nullable=True)
    source = Column(String(50), nullable=True)            # walk-in | referral | social | hoarding | school | other
    referred_by = Column(String(255), nullable=True)
    interested_batch_id = Column(Integer, ForeignKey("batches.id", ondelete="NO ACTION"), nullable=True)
    status = Column(String(20), nullable=False, default="new", index=True)  # new|contacted|visited|offer_given|converted|lost
    lost_reason = Column(String(255), nullable=True)
    next_followup = Column(DateTime(timezone=True), nullable=True)
    notes = Column(Text, nullable=True)                   # dated follow-up log, newest last
    offer_id = Column(Integer, ForeignKey("offers.id"), nullable=True)
    converted_student_id = Column(Integer, ForeignKey("students.id"), nullable=True)
    is_deleted = Column(Boolean, default=False, nullable=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=now_ist)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=now_ist, onupdate=now_ist)
