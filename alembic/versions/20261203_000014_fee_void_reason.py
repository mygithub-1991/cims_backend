"""Record why a fee payment was voided

Revision ID: 20261203_000014
Revises: 20261203_000013
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "20261203_000014"
down_revision: Union[str, None] = "20261203_000013"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("fee_records", sa.Column("void_reason", sa.String(500), nullable=True))


def downgrade() -> None:
    op.drop_column("fee_records", "void_reason")
