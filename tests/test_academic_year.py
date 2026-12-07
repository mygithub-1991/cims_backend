from datetime import datetime

from app.utils.academic_year import all_years, is_valid, label_for_date, next_year


def test_april_starts_new_year():
    assert label_for_date(datetime(2026, 4, 1)) == "2026-2027"
    assert label_for_date(datetime(2026, 3, 31)) == "2025-2026"


def test_december_and_january_share_a_year():
    assert label_for_date(datetime(2026, 12, 7)) == "2026-2027"
    assert label_for_date(datetime(2027, 1, 15)) == "2026-2027"


def test_year_list_is_2026_to_2030():
    years = all_years()
    assert years[0] == "2026-2027" and years[-1] == "2030-2031"
    assert len(years) == 5 and "2024-2025" not in years


def test_next_year():
    assert next_year("2026-2027") == "2027-2028"


def test_is_valid():
    assert is_valid("2026-2027")
    for bad in ("2026-2028", "2026", "26-27", "", None, "2026-2027 "):
        assert not is_valid(bad)
