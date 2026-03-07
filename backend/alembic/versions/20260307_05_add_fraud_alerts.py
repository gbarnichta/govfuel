"""add fraud alerts and fraud reviewer role

Revision ID: 20260307_05
Revises: 20260307_04
Create Date: 2026-03-07 02:30:00
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20260307_05"
down_revision: Union[str, None] = "20260307_04"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("is_fraud_reviewer", sa.Boolean(), nullable=False, server_default=sa.text("false")),
    )

    op.create_table(
        "fraud_alerts",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("transaction_id", sa.Integer(), nullable=False),
        sa.Column("rule_code", sa.String(length=100), nullable=False),
        sa.Column("severity", sa.String(length=20), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False, server_default=sa.text("'open'")),
        sa.Column("reviewed_by_user_id", sa.Integer(), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["reviewed_by_user_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["transaction_id"], ["fuel_transactions.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_fraud_alerts_id", "fraud_alerts", ["id"], unique=False)
    op.create_index("ix_fraud_alerts_transaction_id", "fraud_alerts", ["transaction_id"], unique=False)
    op.create_index("ix_fraud_alerts_rule_code", "fraud_alerts", ["rule_code"], unique=False)
    op.create_index("ix_fraud_alerts_severity", "fraud_alerts", ["severity"], unique=False)
    op.create_index("ix_fraud_alerts_status", "fraud_alerts", ["status"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_fraud_alerts_status", table_name="fraud_alerts")
    op.drop_index("ix_fraud_alerts_severity", table_name="fraud_alerts")
    op.drop_index("ix_fraud_alerts_rule_code", table_name="fraud_alerts")
    op.drop_index("ix_fraud_alerts_transaction_id", table_name="fraud_alerts")
    op.drop_index("ix_fraud_alerts_id", table_name="fraud_alerts")
    op.drop_table("fraud_alerts")

    op.drop_column("users", "is_fraud_reviewer")
