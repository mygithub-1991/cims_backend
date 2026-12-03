from datetime import datetime, timedelta
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.auth import get_current_user
from app.database import get_db
from app.models import Enquiry, Student, User
from app.schemas import EnquiryIn, EnquiryOut, EnquiryUpdate, FollowUpIn, timestamp_to_datetime
from app.utils.academic_year import current_academic_year
from app.utils.timezone import now_ist

router = APIRouter()


def _get(db: Session, enquiry_id: int) -> Enquiry:
    e = db.query(Enquiry).filter(Enquiry.id == enquiry_id, Enquiry.is_deleted == False).first()
    if not e:
        raise HTTPException(status_code=404, detail="Enquiry not found")
    return e


def _dt(ms: Optional[int]):
    return timestamp_to_datetime(ms) if ms is not None else None


@router.get("/", response_model=List[EnquiryOut])
def list_enquiries(
    academic_year: Optional[str] = None,
    status_: Optional[str] = Query(None, alias="status"),
    q: Optional[str] = None,
    due: bool = False,
    db: Session = Depends(get_db),
):
    """due=true -> open enquiries whose next follow-up is today or earlier."""
    query = db.query(Enquiry).filter(Enquiry.is_deleted == False)
    if academic_year:
        query = query.filter(Enquiry.academic_year == academic_year)
    if status_:
        query = query.filter(Enquiry.status == status_)
    if q:
        like = f"%{q}%"
        query = query.filter(Enquiry.child_name.ilike(like) | Enquiry.contact_number.ilike(like) | Enquiry.parent_name.ilike(like))
    if due:
        end_of_today = now_ist().replace(hour=23, minute=59, second=59)
        query = query.filter(Enquiry.status.notin_(["converted", "lost"]), Enquiry.next_followup <= end_of_today)
    return query.order_by(Enquiry.next_followup.is_(None), Enquiry.next_followup, Enquiry.id.desc()).all()


@router.get("/check")
def check_phone(phone: str, db: Session = Depends(get_db)):
    """Duplicate warning before saving: how many enquiries / students already use this number."""
    return {
        "enquiries": db.query(Enquiry).filter(Enquiry.contact_number == phone, Enquiry.is_deleted == False).count(),
        "students": db.query(Student).filter(Student.contact_number == phone, Student.is_deleted == False).count(),
    }


@router.get("/summary")
def summary(academic_year: Optional[str] = None, db: Session = Depends(get_db)):
    """Funnel numbers for the reports screen."""
    base = db.query(Enquiry).filter(Enquiry.is_deleted == False)
    if academic_year:
        base = base.filter(Enquiry.academic_year == academic_year)

    def group(col):
        rows = base.with_entities(col, func.count()).group_by(col).all()
        return {(k or "unknown"): n for k, n in rows}

    by_status = group(Enquiry.status)
    total = sum(by_status.values())
    converted = by_status.get("converted", 0)
    by_source = {}
    for src, st, n in base.with_entities(Enquiry.source, Enquiry.status, func.count()).group_by(Enquiry.source, Enquiry.status).all():
        d = by_source.setdefault(src or "unknown", {"total": 0, "converted": 0})
        d["total"] += n
        if st == "converted":
            d["converted"] += n
    lost = dict(base.filter(Enquiry.status == "lost").with_entities(Enquiry.lost_reason, func.count()).group_by(Enquiry.lost_reason).all())
    return {
        "total": total,
        "converted": converted,
        "conversion_pct": round(100 * converted / total, 1) if total else 0,
        "by_status": by_status,
        "by_source": by_source,
        "lost_reasons": {(k or "unknown"): n for k, n in lost.items()},
    }


@router.post("/", response_model=EnquiryOut, status_code=status.HTTP_201_CREATED)
def create_enquiry(data: EnquiryIn, db: Session = Depends(get_db)):
    d = data.model_dump()
    d["next_followup"] = _dt(d["next_followup"])
    d["academic_year"] = d["academic_year"] or current_academic_year()
    e = Enquiry(**d)
    db.add(e)
    db.commit()
    db.refresh(e)
    return e


@router.put("/{enquiry_id}", response_model=EnquiryOut)
def update_enquiry(enquiry_id: int, data: EnquiryUpdate, db: Session = Depends(get_db)):
    e = _get(db, enquiry_id)
    d = data.model_dump(exclude_unset=True)
    if "next_followup" in d:
        d["next_followup"] = _dt(d["next_followup"])
    if d.get("status") == "lost" and not (d.get("lost_reason") or e.lost_reason):
        raise HTTPException(status_code=400, detail="A lost reason is required")
    for k, v in d.items():
        setattr(e, k, v)
    e.updated_at = now_ist()
    db.commit()
    db.refresh(e)
    return e


@router.post("/{enquiry_id}/followup", response_model=EnquiryOut)
def add_followup(enquiry_id: int, data: FollowUpIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Append a dated line to the log (stamped here so every client writes the same format)."""
    e = _get(db, enquiry_id)
    line = f"{now_ist():%d %b %Y %H:%M} ({user.username}): {data.note.strip()}"
    e.notes = f"{e.notes}\n{line}" if e.notes else line
    if data.next_followup is not None:
        e.next_followup = _dt(data.next_followup)
    if data.status:
        e.status = data.status
    elif e.status == "new":
        e.status = "contacted"
    e.updated_at = now_ist()
    db.commit()
    db.refresh(e)
    return e


@router.delete("/{enquiry_id}")
def delete_enquiry(enquiry_id: int, db: Session = Depends(get_db)):
    e = _get(db, enquiry_id)
    e.is_deleted = True
    e.deleted_at = e.updated_at = now_ist()
    db.commit()
    return {"message": "Enquiry deleted"}
