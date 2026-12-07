"""Announcements published by admin for parents.

Revision ID: 20261209_000018
Revises: 20261208_000017
"""
import sqlalchemy as sa
from alembic import op

revision = "20261209_000018"
down_revision = "20261208_000017"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "announcements",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("message", sa.String(2000), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )


def downgrade():
    op.drop_table("announcements")
