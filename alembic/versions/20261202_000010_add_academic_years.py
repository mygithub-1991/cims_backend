"""Add academic years (master table + per-year data)

Revision ID: 20261202_000010
Revises: 20260408_000009
Create Date: 2026-12-02 00:00:00

- academic_years: master table of years ("2026-2027", April 1 -> March 31). Years 2024-2025 ... 2027-2028 are seeded.
- students, batches, expenses get academic_year, a foreign key to academic_years.label.
  All existing rows belong to 2026-2027.
- students get person_key: a stable id linking the SAME student across academic years
  (promotion creates a new student row in the next year with the same person_key).
- roll_number is now unique per academic year instead of globally.
- fee_records / attendance need no column: they hang off a year-specific student row.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20261202_000010"
down_revision: Union[str, None] = "20260408_000009"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

DEFAULT_YEAR = "2026-2027"
SEED_START_YEARS = [2024, 2025, 2026, 2027]


def upgrade() -> None:
    years = op.create_table(
        "academic_years",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("label", sa.String(length=9), nullable=False, unique=True),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=False),
    )
    import datetime as dt
    op.bulk_insert(years, [
        {"label": f"{y}-{y + 1}", "start_date": dt.date(y, 4, 1), "end_date": dt.date(y + 1, 3, 31)}
        for y in SEED_START_YEARS
    ])

    for table in ("students", "batches", "expenses"):
        op.add_column(
            table,
            sa.Column("academic_year", sa.String(length=9), nullable=False, server_default=DEFAULT_YEAR),
        )
        op.create_foreign_key(f"fk_{table}_academic_year", table, "academic_years", ["academic_year"], ["label"])
        op.create_index(f"ix_{table}_academic_year", table, ["academic_year"])

    op.add_column("students", sa.Column("person_key", sa.String(length=36), nullable=True))
    op.execute("UPDATE students SET person_key = gen_random_uuid()::text WHERE person_key IS NULL")
    op.alter_column("students", "person_key", nullable=False)
    op.create_index("ix_students_person_key", "students", ["person_key"])

    # roll number: unique per academic year, not globally
    op.drop_constraint("students_roll_number_key", "students", type_="unique")
    op.drop_index("ix_students_roll_number", table_name="students")
    op.create_index("ix_students_roll_number", "students", ["roll_number"])
    op.create_unique_constraint("uq_students_roll_year", "students", ["roll_number", "academic_year"])
    op.create_unique_constraint("uq_students_person_year", "students", ["person_key", "academic_year"])


def downgrade() -> None:
    op.drop_constraint("uq_students_person_year", "students", type_="unique")
    op.drop_constraint("uq_students_roll_year", "students", type_="unique")
    op.drop_index("ix_students_roll_number", table_name="students")
    op.create_index("ix_students_roll_number", "students", ["roll_number"], unique=True)
    op.create_unique_constraint("students_roll_number_key", "students", ["roll_number"])
    op.drop_index("ix_students_person_key", table_name="students")
    op.drop_column("students", "person_key")
    for table in ("expenses", "batches", "students"):
        op.drop_index(f"ix_{table}_academic_year", table_name=table)
        op.drop_constraint(f"fk_{table}_academic_year", table, type_="foreignkey")
        op.drop_column(table, "academic_year")
    op.drop_table("academic_years")
