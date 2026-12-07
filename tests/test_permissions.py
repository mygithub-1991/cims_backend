import pytest

from app.models import UserRole
from app.permissions import MATRIX, level, permissions_for

A, AC, R, T, P = UserRole.ADMIN, UserRole.ACCOUNTANT, UserRole.RECEPTION, UserRole.TEACHER, UserRole.PARENT


def test_admin_has_full_access_everywhere():
    assert all(v == "rw" for v in permissions_for(A).values())


def test_parent_has_no_staff_module_at_all():
    assert all(v == "" for v in permissions_for(P).values())


@pytest.mark.parametrize("role,module,expected", [
    (R, "fee_records", "r"),        # reception may look at fees, not collect them
    (R, "students", "rw"),
    (R, "expenses", ""),
    (AC, "fee_records", "rw"),
    (AC, "students", "r"),
    (AC, "enquiries", ""),
    (T, "attendance", "rw"),
    (R, "attendance", "r"),
    (T, "fee_records", ""),
    (T, "expenses", ""),
    (T, "teachers", ""),
])
def test_matrix_rules(role, module, expected):
    assert level(role, module) == expected


def test_only_admin_sees_admin_modules():
    for m in ("teachers", "users", "recovery"):
        assert [r for r in UserRole if level(r, m)] == [A]


def test_unknown_module_is_denied_for_non_admin():
    assert level(R, "nope") == ""


def test_every_matrix_level_is_valid():
    assert all(v in ("r", "rw") for roles in MATRIX.values() for v in roles.values())
