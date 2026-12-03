"""Offers master, enquiries, and offer/discount on students

Revision ID: 20261204_000015
Revises: 20261203_000014
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "20261204_000015"
down_revision: Union[str, None] = "20261203_000014"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TS = sa.DateTime(timezone=True)


def upgrade() -> None:
    op.create_table(
        "offers",
        sa.Column("id", sa.Integer, primary_key=True, index=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("offer_type", sa.String(20), nullable=False),
        sa.Column("value", sa.Float, nullable=False, server_default="0"),
        sa.Column("description", sa.String(500)),
        sa.Column("valid_from", TS),
        sa.Column("valid_to", TS),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default=sa.true()),
        sa.Column("is_deleted", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("deleted_at", TS),
        sa.Column("created_at", TS, nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", TS, nullable=False, server_default=sa.func.now()),
    )
    op.create_table(
        "enquiries",
        sa.Column("id", sa.Integer, primary_key=True, index=True),
        sa.Column("academic_year", sa.String(9), sa.ForeignKey("academic_years.label"), nullable=False, index=True),
        sa.Column("child_name", sa.String(255), nullable=False),
        sa.Column("parent_name", sa.String(255)),
        sa.Column("contact_number", sa.String(20), nullable=False, index=True),
        sa.Column("class_name", sa.String(50)),
        sa.Column("school_name", sa.String(255)),
        sa.Column("source", sa.String(50)),
        sa.Column("referred_by", sa.String(255)),
        sa.Column("interested_batch_id", sa.Integer, sa.ForeignKey("batches.id")),
        sa.Column("status", sa.String(20), nullable=False, server_default="new", index=True),
        sa.Column("lost_reason", sa.String(255)),
        sa.Column("next_followup", TS),
        sa.Column("notes", sa.Text),
        sa.Column("offer_id", sa.Integer, sa.ForeignKey("offers.id")),
        sa.Column("converted_student_id", sa.Integer, sa.ForeignKey("students.id")),
        sa.Column("is_deleted", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("deleted_at", TS),
        sa.Column("created_at", TS, nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", TS, nullable=False, server_default=sa.func.now()),
    )
    op.add_column("students", sa.Column("offer_id", sa.Integer, sa.ForeignKey("offers.id"), nullable=True))
    op.add_column("students", sa.Column("discount_amount", sa.Float, nullable=False, server_default="0"))


def downgrade() -> None:
    op.drop_column("students", "discount_amount")
    op.drop_column("students", "offer_id")
    op.drop_table("enquiries")
    op.drop_table("offers")
