from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from app.database import get_db
from app.utils.tombstones import log_tombstone
from app.models import Batch, AcademicYear
from app.schemas import BatchCreate, BatchUpdate, BatchResponse, BatchCopyYear, timestamp_to_datetime
from app.utils.academic_year import is_valid as valid_year
from app.utils.timezone import now_ist

router = APIRouter()


@router.get("/", response_model=List[BatchResponse])
def get_batches(
    skip: int = 0,
    limit: int = 100,
    include_deleted: bool = False,
    search: str = None,
    academic_year: str = None,
    db: Session = Depends(get_db)
):
    """Get all batches with optional search (and academic-year filter)"""
    query = db.query(Batch)
    if academic_year:
        query = query.filter(Batch.academic_year == academic_year)
    if not include_deleted:
        query = query.filter(Batch.is_deleted == False)
    if search:
        search_pattern = f"%{search}%"
        query = query.filter(
            (Batch.name.ilike(search_pattern)) |
            (Batch.time.ilike(search_pattern))
        )
    batches = query.offset(skip).limit(limit).all()
    return batches


@router.post("/copy-year", response_model=List[BatchResponse], status_code=status.HTTP_201_CREATED)
def copy_batches_to_year(data: BatchCopyYear, db: Session = Depends(get_db)):
    """Copy a year's batches (name, timing, teacher) into another year, skipping names already there."""
    known = {y.label for y in db.query(AcademicYear).all()}
    if data.from_academic_year not in known or data.to_academic_year not in known:
        raise HTTPException(status_code=400, detail="Unknown academic year")
    if data.from_academic_year == data.to_academic_year:
        raise HTTPException(status_code=400, detail="Source and target year are the same")
    have = {b.name for b in db.query(Batch).filter(Batch.academic_year == data.to_academic_year, Batch.is_deleted == False)}
    created = []
    for b in db.query(Batch).filter(Batch.academic_year == data.from_academic_year, Batch.is_deleted == False).all():
        if data.batch_ids is not None and b.id not in data.batch_ids:
            continue
        if b.name in have:
            continue
        nb = Batch(name=b.name, time=b.time, teacher_id=b.teacher_id, academic_year=data.to_academic_year,
                   last_synced_at=now_ist())
        db.add(nb)
        created.append(nb)
    db.commit()
    for nb in created:
        db.refresh(nb)
    return created


@router.get("/{batch_id}", response_model=BatchResponse)
def get_batch(batch_id: int, db: Session = Depends(get_db)):
    """Get a specific batch by ID"""
    batch = db.query(Batch).filter(Batch.id == batch_id).first()
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")
    return batch


@router.post("/", response_model=BatchResponse, status_code=status.HTTP_201_CREATED)
def create_batch(batch: BatchCreate, db: Session = Depends(get_db)):
    """Create a new batch"""
    db_batch = Batch(
        **batch.model_dump(exclude={"device_id"}),
        device_id=batch.device_id,
        last_synced_at=now_ist()
        # created_at and updated_at use defaults from model
    )
    db.add(db_batch)
    db.commit()
    db.refresh(db_batch)
    return db_batch


@router.put("/{batch_id}", response_model=BatchResponse)
def update_batch(
    batch_id: int,
    batch: BatchUpdate,
    db: Session = Depends(get_db)
):
    """Update a batch"""
    db_batch = db.query(Batch).filter(Batch.id == batch_id).first()
    if not db_batch:
        raise HTTPException(status_code=404, detail="Batch not found")

    update_data = batch.model_dump(exclude_unset=True)

    # Convert timestamp fields to datetime
    if "deleted_at" in update_data and update_data["deleted_at"] is not None:
        update_data["deleted_at"] = timestamp_to_datetime(update_data["deleted_at"])
    if "updated_at" in update_data and update_data["updated_at"] is not None:
        update_data["updated_at"] = timestamp_to_datetime(update_data["updated_at"])
    else:
        update_data["updated_at"] = now_ist()

    update_data["last_synced_at"] = now_ist()

    for field, value in update_data.items():
        setattr(db_batch, field, value)

    db.commit()
    db.refresh(db_batch)
    return db_batch


@router.delete("/{batch_id}")
def delete_batch(batch_id: int, soft: bool = True, db: Session = Depends(get_db)):
    """Delete a batch (soft delete by default)"""
    db_batch = db.query(Batch).filter(Batch.id == batch_id).first()
    if not db_batch:
        raise HTTPException(status_code=404, detail="Batch not found")

    if soft:
        db_batch.is_deleted = True
        db_batch.deleted_at = now_ist()
        db_batch.updated_at = now_ist()
        db.commit()
        return {"message": "Batch soft deleted successfully"}
    else:
        log_tombstone(db, "batches", db_batch.id)
        db.delete(db_batch)
        db.commit()
        return {"message": "Batch permanently deleted"}


@router.post("/{batch_id}/restore")
def restore_batch(batch_id: int, db: Session = Depends(get_db)):
    """Restore a soft-deleted batch"""
    db_batch = db.query(Batch).filter(Batch.id == batch_id).first()
    if not db_batch:
        raise HTTPException(status_code=404, detail="Batch not found")

    db_batch.is_deleted = False
    db_batch.deleted_at = None
    db_batch.updated_at = now_ist()
    db.commit()
    db.refresh(db_batch)
    return db_batch
