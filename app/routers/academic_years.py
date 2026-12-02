from datetime import date
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AcademicYear
from app.utils.academic_year import current_academic_year, is_valid

router = APIRouter()


class AcademicYearOut(BaseModel):
    id: int
    label: str
    start_date: date
    end_date: date
    is_current: bool = False

    class Config:
        from_attributes = True


class AcademicYearIn(BaseModel):
    label: str   # e.g. "2028-2029"


def _out(y: AcademicYear) -> AcademicYearOut:
    return AcademicYearOut(id=y.id, label=y.label, start_date=y.start_date, end_date=y.end_date,
                           is_current=(y.label == current_academic_year()))


@router.get("/", response_model=List[AcademicYearOut])
def list_academic_years(db: Session = Depends(get_db)):
    """Years offered in the app's dropdown (from the master table, oldest first)."""
    return [_out(y) for y in db.query(AcademicYear).order_by(AcademicYear.label).all()]


@router.post("/", response_model=AcademicYearOut, status_code=status.HTTP_201_CREATED)
def add_academic_year(data: AcademicYearIn, db: Session = Depends(get_db)):
    """Add a new academic year to the master list (April 1 -> March 31)."""
    if not is_valid(data.label):
        raise HTTPException(status_code=400, detail="Use the format 2028-2029 (consecutive years)")
    if db.query(AcademicYear).filter(AcademicYear.label == data.label).first():
        raise HTTPException(status_code=409, detail="Academic year already exists")
    start = int(data.label[:4])
    y = AcademicYear(label=data.label, start_date=date(start, 4, 1), end_date=date(start + 1, 3, 31))
    db.add(y)
    db.commit()
    db.refresh(y)
    return _out(y)
