"""Academic year helpers. An academic year runs April -> March and is labelled "2026-2027"."""
import re
import uuid
from datetime import datetime
from typing import List, Optional

from app.utils.timezone import now_ist

FIRST_YEAR = 2024          # earliest year offered in the dropdown
_LABEL = re.compile(r"^(\d{4})-(\d{4})$")


def label_for_date(dt: datetime) -> str:
    start = dt.year if dt.month >= 4 else dt.year - 1
    return f"{start}-{start + 1}"


def current_academic_year() -> str:
    return label_for_date(now_ist())


def new_person_key() -> str:
    return str(uuid.uuid4())


def is_valid(label: Optional[str]) -> bool:
    m = _LABEL.match(label or "")
    return bool(m) and int(m.group(2)) == int(m.group(1)) + 1


def next_year(label: str) -> str:
    start = int(label[:4]) + 1
    return f"{start}-{start + 1}"


def all_years() -> List[str]:
    """2024-2025 ... through the year after the current one (so next year can be prepared)."""
    last = int(current_academic_year()[:4]) + 1
    return [f"{y}-{y + 1}" for y in range(FIRST_YEAR, last + 1)]
