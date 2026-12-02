from fastapi import APIRouter
from app.utils.academic_year import all_years, current_academic_year

router = APIRouter()


@router.get("/")
def list_academic_years():
    """Years offered in the app's dropdown, and which one is current (April-March year)."""
    return {"years": all_years(), "current": current_academic_year()}
