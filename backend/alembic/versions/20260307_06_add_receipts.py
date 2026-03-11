"""add receipts table

Revision ID: 20260307_06
Revises: 20260307_05
Create Date: 2026-03-07 03:00:00
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20260307_06"
down_revision: Union[str, None] = "20260307_05"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "receipts",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("transaction_id", sa.Integer(), nullable=False),
        sa.Column("file_url", sa.String(length=500), nullable=False),
        sa.Column("file_type", sa.String(length=100), nullable=False),
        sa.Column("checksum", sa.String(length=128), nullable=False),
        sa.Column("uploaded_by_user_id", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["transaction_id"], ["fuel_transactions.id"]),
        sa.ForeignKeyConstraint(["uploaded_by_user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_receipts_id", "receipts", ["id"], unique=False)
    op.create_index("ix_receipts_transaction_id", "receipts", ["transaction_id"], unique=False)
    op.create_index("ix_receipts_checksum", "receipts", ["checksum"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_receipts_checksum", table_name="receipts")
    op.drop_index("ix_receipts_transaction_id", table_name="receipts")
    op.drop_index("ix_receipts_id", table_name="receipts")
    op.drop_table("receipts")
