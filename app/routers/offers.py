from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.auth import require_role
from app.database import get_db
from app.models import Offer, UserRole
from app.schemas import OfferIn, OfferOut, timestamp_to_datetime
from app.utils.timezone import now_ist

router = APIRouter()
admin_only = Depends(require_role([UserRole.ADMIN]))


def _fields(data: OfferIn) -> dict:
    d = data.model_dump()
    for k in ("valid_from", "valid_to"):
        d[k] = timestamp_to_datetime(d[k]) if d[k] is not None else None
    return d


@router.get("/", response_model=List[OfferOut])
def list_offers(active_only: bool = False, db: Session = Depends(get_db)):
    """Any signed-in user can list offers (to link one); only admins change them."""
    q = db.query(Offer).filter(Offer.is_deleted == False)
    if active_only:
        q = q.filter(Offer.is_active == True)
    return q.order_by(Offer.name).all()


@router.post("/", response_model=OfferOut, status_code=status.HTTP_201_CREATED, dependencies=[admin_only])
def create_offer(data: OfferIn, db: Session = Depends(get_db)):
    offer = Offer(**_fields(data))
    db.add(offer)
    db.commit()
    db.refresh(offer)
    return offer


@router.put("/{offer_id}", response_model=OfferOut, dependencies=[admin_only])
def update_offer(offer_id: int, data: OfferIn, db: Session = Depends(get_db)):
    offer = db.query(Offer).filter(Offer.id == offer_id, Offer.is_deleted == False).first()
    if not offer:
        raise HTTPException(status_code=404, detail="Offer not found")
    for k, v in _fields(data).items():
        setattr(offer, k, v)
    offer.updated_at = now_ist()
    db.commit()
    db.refresh(offer)
    return offer


@router.delete("/{offer_id}", dependencies=[admin_only])
def delete_offer(offer_id: int, db: Session = Depends(get_db)):
    """Soft delete: students/enquiries already linked keep their link."""
    offer = db.query(Offer).filter(Offer.id == offer_id, Offer.is_deleted == False).first()
    if not offer:
        raise HTTPException(status_code=404, detail="Offer not found")
    offer.is_deleted = True
    offer.is_active = False
    offer.deleted_at = offer.updated_at = now_ist()
    db.commit()
    return {"message": "Offer deleted"}
