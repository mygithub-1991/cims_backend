"""Record why a student was deleted

Revision ID: 20261203_000012
Revises: 20261202_000011
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "20261203_000012"
down_revision: Union[str, None] = "20261202_000011"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("students", sa.Column("delete_reason", sa.String(500), nullable=True))


def downgrade() -> None:
    op.drop_column("students", "delete_reason")
