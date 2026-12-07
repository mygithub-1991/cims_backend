"""Parent portal: a parent sees only the children linked to their login. Admin manages the links."""
from datetime import timedelta
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.auth import get_current_user, require_role
from app.database import get_db
from app.models import Announcement, Attendance, Student, User, UserChild, UserRole
from app.utils.timezone import now_ist

router = APIRouter()


class LinkIn(BaseModel):
    student_ids: List[int]   # any row of the child (any year); the link is stored on person_key


@router.get("/links/{user_id}")
def get_links(user_id: int, _=Depends(require_role([UserRole.ADMIN])), db: Session = Depends(get_db)):
    keys = [k for (k,) in db.query(UserChild.person_key).filter(UserChild.user_id == user_id)]
    rows = db.query(Student).filter(Student.person_key.in_(keys), Student.is_deleted == False).order_by(Student.academic_year.desc()).all() if keys else []  # noqa: E712
    seen, out = set(), []
    for s in rows:
        if s.person_key not in seen:
            seen.add(s.person_key)
            out.append({"student_id": s.id, "name": s.name, "roll_number": s.roll_number, "academic_year": s.academic_year})
    return out


@router.put("/links/{user_id}")
def set_links(user_id: int, body: LinkIn, _=Depends(require_role([UserRole.ADMIN])), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id, User.is_deleted == False).first()  # noqa: E712
    if not user or user.role != UserRole.PARENT:
        raise HTTPException(400, "Links can only be set on a parent user")
    keys = {s.person_key for s in db.query(Student).filter(Student.id.in_(body.student_ids))}
    if len(keys) != len(set(body.student_ids)) and not keys:
        raise HTTPException(400, "No matching students")
    db.query(UserChild).filter(UserChild.user_id == user_id).delete()
    for k in keys:
        db.add(UserChild(user_id=user_id, person_key=k))
    db.commit()
    return {"linked": len(keys)}


@router.get("/children")
def my_children(user: User = Depends(require_role([UserRole.PARENT])), db: Session = Depends(get_db)):
    keys = [k for (k,) in db.query(UserChild.person_key).filter(UserChild.user_id == user.id)]
    if not keys:
        return []
    since = now_ist() - timedelta(days=30)
    out = []
    for key in keys:
        years = db.query(Student).filter(Student.person_key == key, Student.is_deleted == False).order_by(Student.academic_year.desc()).all()  # noqa: E712
        if not years:
            continue
        latest = years[0]
        att = db.query(Attendance).filter(Attendance.student_id == latest.id, Attendance.is_deleted == False, Attendance.date >= since).all()  # noqa: E712
        out.append({
            "name": latest.name, "roll_number": latest.roll_number,
            "batch": latest.batch.name if latest.batch else None,
            "attendance_30d": {"present": sum(1 for a in att if a.is_present), "total": len(att)},
            "years": [{
                "academic_year": s.academic_year, "total_fees": s.total_fees, "paid_fees": s.paid_fees,
                "pending": max(0.0, s.total_fees - s.paid_fees),
                "payments": [{"receipt_id": f.receipt_id, "amount": f.amount_paid, "method": f.payment_method,
                              "date": int(f.date.timestamp() * 1000)}
                             for f in sorted((f for f in s.fee_records if not f.is_deleted), key=lambda f: f.date, reverse=True)],
            } for s in years],
        })
    return out


class AnnouncementIn(BaseModel):
    title: str
    message: str


def _ann(a: Announcement):
    return {"id": a.id, "title": a.title, "message": a.message, "created_at": int(a.created_at.timestamp() * 1000)}


@router.post("/announcements")
def publish(body: AnnouncementIn, _=Depends(require_role([UserRole.ADMIN])), db: Session = Depends(get_db)):
    if not body.title.strip() or not body.message.strip():
        raise HTTPException(400, "Title and message are required")
    a = Announcement(title=body.title.strip()[:200], message=body.message.strip()[:2000])
    db.add(a); db.commit(); db.refresh(a)
    return _ann(a)


@router.get("/announcements")
def announcements(_=Depends(require_role([UserRole.ADMIN, UserRole.PARENT])), db: Session = Depends(get_db)):
    return [_ann(a) for a in db.query(Announcement).order_by(Announcement.id.desc()).limit(30)]


@router.delete("/announcements/{ann_id}")
def unpublish(ann_id: int, _=Depends(require_role([UserRole.ADMIN])), db: Session = Depends(get_db)):
    db.query(Announcement).filter(Announcement.id == ann_id).delete()
    db.commit()
    return {"deleted": ann_id}
