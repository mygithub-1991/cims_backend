"""Make every server-side change reach the mobile app

- fee_records / attendance get updated_at so edits and voids are included in the phone's pull
  (the pull used created_at, so only brand-new rows ever arrived)
- sync_tombstones records permanently deleted rows so the phone can remove them too

Revision ID: 20261202_000011
Revises: 20261202_000010
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20261202_000011"
down_revision: Union[str, None] = "20261202_000010"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    for table in ("fee_records", "attendance"):
        op.add_column(table, sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True))
        op.execute(f"UPDATE {table} SET updated_at = created_at")
        op.alter_column(table, "updated_at", nullable=False, server_default=sa.text("now()"))
        op.create_index(f"ix_{table}_updated_at", table, ["updated_at"])

    op.create_table(
        "sync_tombstones",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("entity", sa.String(length=30), nullable=False),
        sa.Column("entity_id", sa.Integer(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
    )
    op.create_index("ix_sync_tombstones_deleted_at", "sync_tombstones", ["deleted_at"])


def downgrade() -> None:
    op.drop_index("ix_sync_tombstones_deleted_at", table_name="sync_tombstones")
    op.drop_table("sync_tombstones")
    for table in ("attendance", "fee_records"):
        op.drop_index(f"ix_{table}_updated_at", table_name=table)
        op.drop_column(table, "updated_at")
