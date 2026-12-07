"""Single source of truth for who may touch what. 'r' = read (GET), 'rw' = read + write.

Enforced centrally in main.py (one dependency per router) and sent to web/mobile via
GET /api/auth/permissions so their menus follow the same table.
shortcut: access is per module, not per record (a teacher sees all batches, not only their own) - add row scoping if needed.
"""
from fastapi import Depends, HTTPException, Request, status

from app.auth import get_current_user
from app.models import User, UserRole

A, AC, R, T, P = UserRole.ADMIN, UserRole.ACCOUNTANT, UserRole.RECEPTION, UserRole.TEACHER, UserRole.PARENT

# module -> {role: level}. Admin is always 'rw' (added below). Parent has no staff module: it uses /api/parent only.
MATRIX = {
    "students":       {AC: "r", R: "rw", T: "r"},
    "fee_records":    {AC: "rw", R: "r"},
    "expenses":       {AC: "rw"},
    "enquiries":      {R: "rw"},
    "offers":         {AC: "r", R: "r"},
    "attendance":     {AC: "r", R: "r", T: "rw"},   # read-only for staff who send parent updates
    "batches":        {AC: "r", R: "r", T: "r"},
    "teachers":       {},
    "schools":        {AC: "r", R: "r", T: "r"},
    "academic_years": {AC: "r", R: "r", T: "r"},
    "sync":           {AC: "rw", R: "rw", T: "rw"},
    "reports":        {AC: "r"},
    "recovery":       {},
    "users":          {},
}


def level(role: UserRole, module: str) -> str:
    if role == A:
        return "rw"
    return MATRIX.get(module, {}).get(role, "")


def permissions_for(role: UserRole) -> dict:
    return {m: level(role, m) for m in MATRIX}


def access(module: str):
    """Router-level dependency: GET/HEAD/OPTIONS need read, anything else needs write."""
    async def checker(request: Request, user: User = Depends(get_current_user)) -> User:
        role = user.role if isinstance(user.role, UserRole) else UserRole(user.role)
        have = level(role, module)
        need = "r" if request.method in ("GET", "HEAD", "OPTIONS") else "rw"
        if not have or (need == "rw" and have != "rw"):
            raise HTTPException(status.HTTP_403_FORBIDDEN, f"Your role ({role.value}) cannot {'change' if need == 'rw' else 'view'} {module.replace('_', ' ')}")
        return user
    return checker
