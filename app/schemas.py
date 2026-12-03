from pydantic import BaseModel, Field, field_validator
from app.utils.academic_year import current_academic_year, new_person_key, is_valid as _valid_year
from typing import Optional, List, Any
from datetime import datetime

# Import IST timezone utilities
from app.utils.timezone import (
    timestamp_to_ist_datetime as timestamp_to_datetime,
    datetime_to_timestamp,
    IST
)


# School Schemas
class SchoolBase(BaseModel):
    school_name: str
    address: str
    pincode: str


class SchoolCreate(SchoolBase):
    device_id: Optional[str] = None
    is_deleted: bool = False
    deleted_at: Optional[int] = None


class SchoolUpdate(BaseModel):
    school_name: Optional[str] = None
    address: Optional[str] = None
    pincode: Optional[str] = None
    is_deleted: Optional[bool] = None
    deleted_at: Optional[int] = None
    updated_at: Optional[int] = None


class SchoolResponse(SchoolBase):
    id: int
    is_deleted: bool
    deleted_at: Optional[int] = Field(None, description="Deletion timestamp (Unix milliseconds, IST)")
    created_at: int = Field(..., description="Creation timestamp (Unix milliseconds, IST)")
    updated_at: int = Field(..., description="Last update timestamp (Unix milliseconds, IST)")
    last_synced_at: Optional[int] = Field(None, description="Last sync timestamp (Unix milliseconds, IST)")

    @field_validator('deleted_at', 'created_at', 'updated_at', 'last_synced_at', mode='before')
    @classmethod
    def convert_datetime_to_timestamp(cls, v: Any) -> Optional[int]:
        if v is None:
            return None
        if isinstance(v, datetime):
            return datetime_to_timestamp(v)
        return v

    class Config:
        from_attributes = True


# Teacher Schemas
class TeacherBase(BaseModel):
    name: str
    subject: str
    contact_number: str
    salary: float
    date_of_joining: int = Field(..., description="Joining date (Unix milliseconds, IST)")


class TeacherCreate(TeacherBase):
    device_id: Optional[str] = None
    is_deleted: bool = False
    deleted_at: Optional[int] = None


class TeacherUpdate(BaseModel):
    name: Optional[str] = None
    subject: Optional[str] = None
    contact_number: Optional[str] = None
    salary: Optional[float] = None
    date_of_joining: Optional[int] = None
    is_deleted: Optional[bool] = None
    deleted_at: Optional[int] = None
    updated_at: Optional[int] = None


class TeacherResponse(TeacherBase):
    id: int
    is_deleted: bool
    deleted_at: Optional[int] = Field(None, description="Deletion timestamp (Unix milliseconds, IST)")
    created_at: int = Field(..., description="Creation timestamp (Unix milliseconds, IST)")
    updated_at: int = Field(..., description="Last update timestamp (Unix milliseconds, IST)")
    last_synced_at: Optional[int] = Field(None, description="Last sync timestamp (Unix milliseconds, IST)")

    @field_validator('date_of_joining', 'deleted_at', 'created_at', 'updated_at', 'last_synced_at', mode='before')
    @classmethod
    def convert_datetime_to_timestamp(cls, v: Any) -> Optional[int]:
        if v is None:
            return None
        if isinstance(v, datetime):
            return datetime_to_timestamp(v)
        return v

    class Config:
        from_attributes = True


# Batch Schemas
class BatchBase(BaseModel):
    name: str
    time: str
    teacher_id: int
    academic_year: str = Field(default_factory=current_academic_year, description="e.g. 2026-2027")

    _v_year = field_validator('academic_year')(lambda cls, v: _check_year(v))


class BatchCreate(BatchBase):
    device_id: Optional[str] = None
    is_deleted: bool = False
    deleted_at: Optional[int] = None


class BatchUpdate(BaseModel):
    name: Optional[str] = None
    time: Optional[str] = None
    teacher_id: Optional[int] = None
    is_deleted: Optional[bool] = None
    deleted_at: Optional[int] = None
    updated_at: Optional[int] = None


class BatchResponse(BatchBase):
    id: int
    is_deleted: bool
    deleted_at: Optional[int] = Field(None, description="Deletion timestamp (Unix milliseconds, IST)")
    created_at: int = Field(..., description="Creation timestamp (Unix milliseconds, IST)")
    updated_at: int = Field(..., description="Last update timestamp (Unix milliseconds, IST)")
    last_synced_at: Optional[int] = Field(None, description="Last sync timestamp (Unix milliseconds, IST)")

    @field_validator('deleted_at', 'created_at', 'updated_at', 'last_synced_at', mode='before')
    @classmethod
    def convert_datetime_to_timestamp(cls, v: Any) -> Optional[int]:
        if v is None:
            return None
        if isinstance(v, datetime):
            return datetime_to_timestamp(v)
        return v

    class Config:
        from_attributes = True


# Student Schemas
class StudentBase(BaseModel):
    roll_number: str
    name: str
    contact_number: str
    total_fees: float
    batch_id: int
    payment_mode: str
    installment_type: Optional[str] = None
    referred_by: Optional[str] = None
    board: Optional[str] = None
    school_id: Optional[int] = None
    offer_id: Optional[int] = None
    discount_amount: float = 0.0   # total_fees is already net of this
    academic_year: str = Field(default_factory=current_academic_year, description="e.g. 2026-2027")
    person_key: str = Field(default_factory=new_person_key, description="Same value for the same student in every academic year")

    _v_year = field_validator('academic_year')(lambda cls, v: _check_year(v))


class StudentCreate(StudentBase):
    device_id: Optional[str] = None
    is_deleted: bool = False
    deleted_at: Optional[int] = None
    delete_reason: Optional[str] = None
    cancelled_at: Optional[int] = None
    cancel_reason: Optional[str] = None


class StudentUpdate(BaseModel):
    name: Optional[str] = None
    contact_number: Optional[str] = None
    total_fees: Optional[float] = None
    batch_id: Optional[int] = None
    payment_mode: Optional[str] = None
    installment_type: Optional[str] = None
    referred_by: Optional[str] = None
    board: Optional[str] = None
    school_id: Optional[int] = None
    offer_id: Optional[int] = None
    discount_amount: Optional[float] = None
    is_deleted: Optional[bool] = None
    deleted_at: Optional[int] = None
    delete_reason: Optional[str] = None
    updated_at: Optional[int] = None


class StudentResponse(StudentBase):
    id: int
    paid_fees: float = Field(..., description="Total paid fees (computed from fee_records)")
    is_deleted: bool
    delete_reason: Optional[str] = None
    cancelled_at: Optional[int] = Field(None, description="Admission cancelled (Unix milliseconds, IST)")
    cancel_reason: Optional[str] = None
    deleted_at: Optional[int] = Field(None, description="Deletion timestamp (Unix milliseconds, IST)")
    created_at: int = Field(..., description="Creation timestamp (Unix milliseconds, IST)")
    updated_at: int = Field(..., description="Last update timestamp (Unix milliseconds, IST)")
    last_synced_at: Optional[int] = Field(None, description="Last sync timestamp (Unix milliseconds, IST)")

    @field_validator('deleted_at', 'cancelled_at', 'created_at', 'updated_at', 'last_synced_at', mode='before')
    @classmethod
    def convert_datetime_to_timestamp(cls, v: Any) -> Optional[int]:
        if v is None:
            return None
        if isinstance(v, datetime):
            return datetime_to_timestamp(v)
        return v

    class Config:
        from_attributes = True


# FeeRecord Schemas
class FeeRecordBase(BaseModel):
    student_id: int
    amount_paid: float
    payment_method: str
    date: int = Field(..., description="Payment date (Unix milliseconds, IST)")
    receipt_id: str
    remarks: Optional[str] = None


class FeeRecordCreate(FeeRecordBase):
    device_id: Optional[str] = None
    is_deleted: bool = False
    deleted_at: Optional[int] = None
    void_reason: Optional[str] = None


class FeeRecordResponse(FeeRecordBase):
    id: int
    is_deleted: bool
    void_reason: Optional[str] = None
    deleted_at: Optional[int] = Field(None, description="Deletion timestamp (Unix milliseconds, IST)")
    created_at: int = Field(..., description="Creation timestamp (Unix milliseconds, IST)")
    last_synced_at: Optional[int] = Field(None, description="Last sync timestamp (Unix milliseconds, IST)")

    @field_validator('date', 'deleted_at', 'created_at', 'last_synced_at', mode='before')
    @classmethod
    def convert_datetime_to_timestamp(cls, v: Any) -> Optional[int]:
        if v is None:
            return None
        if isinstance(v, datetime):
            return datetime_to_timestamp(v)
        return v

    class Config:
        from_attributes = True


# Attendance Schemas
class AttendanceBase(BaseModel):
    student_id: int
    date: int = Field(..., description="Attendance date (Unix milliseconds, IST)")
    is_present: bool


class AttendanceCreate(AttendanceBase):
    device_id: Optional[str] = None


class AttendanceResponse(AttendanceBase):
    id: int
    is_deleted: bool
    deleted_at: Optional[int] = Field(None, description="Deletion timestamp (Unix milliseconds, IST)")
    created_at: int = Field(..., description="Creation timestamp (Unix milliseconds, IST)")
    last_synced_at: Optional[int] = Field(None, description="Last sync timestamp (Unix milliseconds, IST)")

    @field_validator('date', 'deleted_at', 'created_at', 'last_synced_at', mode='before')
    @classmethod
    def convert_datetime_to_timestamp(cls, v: Any) -> Optional[int]:
        if v is None:
            return None
        if isinstance(v, datetime):
            return datetime_to_timestamp(v)
        return v

    class Config:
        from_attributes = True


# Sync Schemas
class ExpenseBase(BaseModel):
    category: str
    description: str
    amount: float
    expense_date: int = Field(..., description="Expense date (Unix milliseconds, IST)")
    payment_method: str
    vendor_name: Optional[str] = None
    receipt_number: Optional[str] = None
    notes: Optional[str] = None
    academic_year: str = Field(default_factory=current_academic_year, description="e.g. 2026-2027")

    _v_year = field_validator('academic_year')(lambda cls, v: _check_year(v))


class ExpenseCreate(ExpenseBase):
    device_id: Optional[str] = None
    is_deleted: bool = False
    deleted_at: Optional[int] = None


class ExpenseUpdate(BaseModel):
    category: Optional[str] = None
    description: Optional[str] = None
    amount: Optional[float] = None
    expense_date: Optional[int] = None
    payment_method: Optional[str] = None
    vendor_name: Optional[str] = None
    receipt_number: Optional[str] = None
    notes: Optional[str] = None
    is_deleted: Optional[bool] = None
    deleted_at: Optional[int] = None
    updated_at: Optional[int] = None


class ExpenseResponse(ExpenseBase):
    id: int
    is_deleted: bool
    deleted_at: Optional[int] = Field(None, description="Deletion timestamp (Unix milliseconds, IST)")
    created_at: int = Field(..., description="Creation timestamp (Unix milliseconds, IST)")
    updated_at: int = Field(..., description="Last update timestamp (Unix milliseconds, IST)")
    last_synced_at: Optional[int] = Field(None, description="Last sync timestamp (Unix milliseconds, IST)")

    @field_validator('expense_date', 'deleted_at', 'created_at', 'updated_at', 'last_synced_at', mode='before')
    @classmethod
    def convert_datetime_to_timestamp(cls, v: Any) -> Optional[int]:
        if v is None:
            return None
        if isinstance(v, datetime):
            return datetime_to_timestamp(v)
        return v

    class Config:
        from_attributes = True


class SchoolPush(SchoolCreate):
    client_id: Optional[int] = None   # the phone's local id, echoed back in the response


class TeacherPush(TeacherCreate):
    client_id: Optional[int] = None   # the phone's local id, echoed back in the response


class BatchPush(BatchCreate):
    client_id: Optional[int] = None   # the phone's local id, echoed back in the response


class StudentPush(StudentCreate):
    client_id: Optional[int] = None   # the phone's local id, echoed back in the response


class FeeRecordPush(FeeRecordCreate):
    client_id: Optional[int] = None   # the phone's local id, echoed back in the response


class AttendancePush(AttendanceCreate):
    client_id: Optional[int] = None   # the phone's local id, echoed back in the response


class ExpensePush(ExpenseCreate):
    client_id: Optional[int] = None
    # Server id the device already knows (None for an expense it has never synced)
    id: Optional[int] = None


class BulkExpenseCreate(BaseModel):
    expenses: List[ExpensePush]
class SyncRequest(BaseModel):
    device_id: str
    last_sync_timestamp: int  # Client's last sync time


class FeeRecordUpdate(BaseModel):
    amount_paid: Optional[float] = None
    payment_method: Optional[str] = None
    date: Optional[int] = None
    remarks: Optional[str] = None
    is_deleted: Optional[bool] = None


class AttendanceUpdate(BaseModel):
    is_present: Optional[bool] = None
    is_deleted: Optional[bool] = None


class TombstoneOut(BaseModel):
    entity: str
    entity_id: int


class SyncData(BaseModel):
    schools: List[SchoolResponse] = []
    teachers: List[TeacherResponse] = []
    batches: List[BatchResponse] = []
    students: List[StudentResponse] = []
    fee_records: List[FeeRecordResponse] = []
    attendance: List[AttendanceResponse] = []
    expenses: List[ExpenseResponse] = []
    tombstones: List[TombstoneOut] = []


class SyncResponse(BaseModel):
    success: bool
    message: str
    server_timestamp: int
    data: SyncData


# Bulk operations for sync
class BulkSchoolCreate(BaseModel):
    schools: List[SchoolPush]


class BulkTeacherCreate(BaseModel):
    teachers: List[TeacherPush]


class BulkBatchCreate(BaseModel):
    batches: List[BatchPush]


class BulkStudentCreate(BaseModel):
    students: List[StudentPush]


class BulkFeeRecordCreate(BaseModel):
    fee_records: List[FeeRecordPush]


class BulkAttendanceCreate(BaseModel):
    attendance: List[AttendancePush]


# Expense Schemas


def _check_year(v: str) -> str:
    if not _valid_year(v):
        raise ValueError("academic_year must look like 2026-2027")
    return v


# Promotion (move a student into another academic year)
class StudentPromote(BaseModel):
    to_academic_year: str
    batch_id: int
    total_fees: float
    payment_mode: str
    installment_type: Optional[str] = None
    roll_number: Optional[str] = None   # defaults to the current roll number
    referred_by: Optional[str] = None
    board: Optional[str] = None
    school_id: Optional[int] = None
    device_id: Optional[str] = None


class StudentCancel(BaseModel):
    """Cancel an admission. Fees are non-refundable by default; refund_amount > 0 is an approved exception."""
    reason: str
    refund_amount: float = 0
    refund_mode: Optional[str] = None
    refund_reason: Optional[str] = None
    reference: Optional[str] = None


class BatchCopyYear(BaseModel):
    from_academic_year: str
    to_academic_year: str
    batch_ids: Optional[List[int]] = None  # copy only these batches; None = all


# ---------- Offers & Enquiries (timestamps are Unix milliseconds, like everything else) ----------
def _ms(v: Any) -> Optional[int]:
    return datetime_to_timestamp(v) if isinstance(v, datetime) else v


class OfferIn(BaseModel):
    name: str
    offer_type: str = Field(..., pattern="^(percent|flat|perk)$")
    value: float = Field(0.0, ge=0)
    description: Optional[str] = None
    valid_from: Optional[int] = None
    valid_to: Optional[int] = None
    is_active: bool = True


class OfferOut(BaseModel):
    id: int
    name: str
    offer_type: str
    value: float
    description: Optional[str] = None
    valid_from: Optional[int] = None
    valid_to: Optional[int] = None
    is_active: bool
    updated_at: int

    @field_validator('valid_from', 'valid_to', 'updated_at', mode='before')
    @classmethod
    def _to_ms(cls, v: Any):
        return _ms(v)

    class Config:
        from_attributes = True


class EnquiryIn(BaseModel):
    child_name: str
    parent_name: Optional[str] = None
    contact_number: str
    class_name: Optional[str] = None
    school_name: Optional[str] = None
    source: Optional[str] = None
    referred_by: Optional[str] = None
    interested_batch_id: Optional[int] = None
    next_followup: Optional[int] = None
    offer_id: Optional[int] = None
    notes: Optional[str] = None
    academic_year: Optional[str] = None


class EnquiryUpdate(BaseModel):
    child_name: Optional[str] = None
    parent_name: Optional[str] = None
    contact_number: Optional[str] = None
    class_name: Optional[str] = None
    school_name: Optional[str] = None
    source: Optional[str] = None
    referred_by: Optional[str] = None
    interested_batch_id: Optional[int] = None
    status: Optional[str] = Field(None, pattern="^(new|contacted|visited|offer_given|converted|lost)$")
    lost_reason: Optional[str] = None
    next_followup: Optional[int] = None
    offer_id: Optional[int] = None
    converted_student_id: Optional[int] = None


class FollowUpIn(BaseModel):
    note: str
    next_followup: Optional[int] = None
    status: Optional[str] = Field(None, pattern="^(new|contacted|visited|offer_given|converted|lost)$")


class EnquiryOut(BaseModel):
    id: int
    academic_year: str
    child_name: str
    parent_name: Optional[str] = None
    contact_number: str
    class_name: Optional[str] = None
    school_name: Optional[str] = None
    source: Optional[str] = None
    referred_by: Optional[str] = None
    interested_batch_id: Optional[int] = None
    status: str
    lost_reason: Optional[str] = None
    next_followup: Optional[int] = None
    notes: Optional[str] = None
    offer_id: Optional[int] = None
    converted_student_id: Optional[int] = None
    created_at: int
    updated_at: int

    @field_validator('next_followup', 'created_at', 'updated_at', mode='before')
    @classmethod
    def _to_ms(cls, v: Any):
        return _ms(v)

    class Config:
        from_attributes = True
