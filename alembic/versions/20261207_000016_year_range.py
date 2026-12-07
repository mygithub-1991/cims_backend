"""Academic years run 2026-2027 .. 2030-2031: add the later years, drop earlier ones nobody uses.

Revision ID: 20261207_000016
Revises: 20261204_000015
"""
from alembic import op

revision = "20261207_000016"
down_revision = "20261204_000015"
branch_labels = None
depends_on = None

TABLES = ("students", "batches", "expenses", "enquiries")


def upgrade():
    for y in range(2028, 2031):
        op.execute(f"INSERT INTO academic_years (label, start_date, end_date) "
                   f"SELECT '{y}-{y + 1}', '{y}-04-01', '{y + 1}-03-31' "
                   f"WHERE NOT EXISTS (SELECT 1 FROM academic_years WHERE label = '{y}-{y + 1}')")
    # only years no row refers to are removed, so no data is ever lost or orphaned
    for old in ("2024-2025", "2025-2026"):
        used = " OR ".join(f"EXISTS (SELECT 1 FROM {t} WHERE academic_year = '{old}')" for t in TABLES)
        op.execute(f"DELETE FROM academic_years WHERE label = '{old}' AND NOT ({used})")


def downgrade():
    pass
