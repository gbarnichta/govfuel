"""add fuel policies table

Revision ID: 20260307_04
Revises: 20260307_03
Create Date: 2026-03-07 01:00:00
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20260307_04"
down_revision: Union[str, None] = "20260307_03"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "fuel_policies",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("agency_name", sa.String(length=255), nullable=True),
        sa.Column("vehicle_id", sa.Integer(), nullable=True),
        sa.Column("max_liters_per_txn", sa.Float(), nullable=False),
        sa.Column("max_amount_per_txn", sa.Float(), nullable=False),
        sa.Column("max_txns_per_day", sa.Integer(), nullable=False),
        sa.Column("allowed_start_hour", sa.Integer(), nullable=True),
        sa.Column("allowed_end_hour", sa.Integer(), nullable=True),
        sa.Column("allowed_regions_json", sa.Text(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["vehicle_id"], ["vehicles.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_fuel_policies_id", "fuel_policies", ["id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_fuel_policies_id", table_name="fuel_policies")
    op.drop_table("fuel_policies")
