"""Cancelled (withdrawn) admissions

Revision ID: 20261203_000013
Revises: 20261203_000012
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "20261203_000013"
down_revision: Union[str, None] = "20261203_000012"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("students", sa.Column("cancelled_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("students", sa.Column("cancel_reason", sa.String(500), nullable=True))


def downgrade() -> None:
    op.drop_column("students", "cancel_reason")
    op.drop_column("students", "cancelled_at")
