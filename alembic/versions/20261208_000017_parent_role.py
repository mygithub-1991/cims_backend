"""Parent role + user_children links.

Revision ID: 20261208_000017
Revises: 20261207_000016
"""
import sqlalchemy as sa
from alembic import op

revision = "20261208_000017"
down_revision = "20261207_000016"
branch_labels = None
depends_on = None


def upgrade():
    with op.get_context().autocommit_block():
        op.execute("ALTER TYPE userrole ADD VALUE IF NOT EXISTS 'PARENT'")
    op.create_table(
        "user_children",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("person_key", sa.String(36), nullable=False),
        sa.UniqueConstraint("user_id", "person_key"),
    )
    op.create_index("ix_user_children_user_id", "user_children", ["user_id"])
    op.create_index("ix_user_children_person_key", "user_children", ["person_key"])


def downgrade():
    op.drop_table("user_children")   # the enum value stays: Postgres cannot drop one
