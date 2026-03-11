"""phase 7 cloud and security foundation

Revision ID: 20260307_07
Revises: 20260307_06
Create Date: 2026-03-07 12:00:00
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20260307_07"
down_revision: Union[str, None] = "20260307_06"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "institutions",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("code", sa.String(length=100), nullable=False),
        sa.Column("type", sa.String(length=100), nullable=False, server_default=sa.text("'ministerio'")),
        sa.Column("province", sa.String(length=100), nullable=True),
        sa.Column("municipality", sa.String(length=100), nullable=True),
        sa.Column("branding_json", sa.Text(), nullable=True),
        sa.Column("is_pilot", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_institutions_id", "institutions", ["id"], unique=False)
    op.create_index("ix_institutions_name", "institutions", ["name"], unique=True)
    op.create_index("ix_institutions_code", "institutions", ["code"], unique=True)

    op.add_column("users", sa.Column("institution_id", sa.Integer(), nullable=True))
    op.create_index("ix_users_institution_id", "users", ["institution_id"], unique=False)
    op.create_foreign_key("fk_users_institution_id", "users", "institutions", ["institution_id"], ["id"])

    op.add_column("vehicles", sa.Column("institution_id", sa.Integer(), nullable=True))
    op.create_index("ix_vehicles_institution_id", "vehicles", ["institution_id"], unique=False)
    op.create_foreign_key("fk_vehicles_institution_id", "vehicles", "institutions", ["institution_id"], ["id"])

    op.add_column("stations", sa.Column("institution_id", sa.Integer(), nullable=True))
    op.create_index("ix_stations_institution_id", "stations", ["institution_id"], unique=False)
    op.create_foreign_key("fk_stations_institution_id", "stations", "institutions", ["institution_id"], ["id"])

    op.add_column("fuel_transactions", sa.Column("institution_id", sa.Integer(), nullable=True))
    op.create_index("ix_fuel_transactions_institution_id", "fuel_transactions", ["institution_id"], unique=False)
    op.create_foreign_key(
        "fk_fuel_transactions_institution_id",
        "fuel_transactions",
        "institutions",
        ["institution_id"],
        ["id"],
    )

    op.create_table(
        "security_events",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("event_type", sa.String(length=80), nullable=False),
        sa.Column("severity", sa.String(length=20), nullable=False, server_default=sa.text("'low'")),
        sa.Column("actor_user_id", sa.Integer(), nullable=True),
        sa.Column("actor_role", sa.String(length=100), nullable=True),
        sa.Column("request_id", sa.String(length=100), nullable=True),
        sa.Column("path", sa.String(length=255), nullable=False),
        sa.Column("method", sa.String(length=10), nullable=False),
        sa.Column("ip_address", sa.String(length=64), nullable=True),
        sa.Column("user_agent", sa.String(length=255), nullable=True),
        sa.Column("outcome", sa.String(length=30), nullable=False, server_default=sa.text("'success'")),
        sa.Column("details_json", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["actor_user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index("ix_security_events_id", "security_events", ["id"], unique=False)
    op.create_index("ix_security_events_event_type", "security_events", ["event_type"], unique=False)
    op.create_index("ix_security_events_severity", "security_events", ["severity"], unique=False)
    op.create_index("ix_security_events_actor_user_id", "security_events", ["actor_user_id"], unique=False)
    op.create_index("ix_security_events_request_id", "security_events", ["request_id"], unique=False)
    op.create_index("ix_security_events_path", "security_events", ["path"], unique=False)
    op.create_index("ix_security_events_outcome", "security_events", ["outcome"], unique=False)
    op.create_index("ix_security_events_created_at", "security_events", ["created_at"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_security_events_created_at", table_name="security_events")
    op.drop_index("ix_security_events_outcome", table_name="security_events")
    op.drop_index("ix_security_events_path", table_name="security_events")
    op.drop_index("ix_security_events_request_id", table_name="security_events")
    op.drop_index("ix_security_events_actor_user_id", table_name="security_events")
    op.drop_index("ix_security_events_severity", table_name="security_events")
    op.drop_index("ix_security_events_event_type", table_name="security_events")
    op.drop_index("ix_security_events_id", table_name="security_events")
    op.drop_table("security_events")

    op.drop_constraint("fk_fuel_transactions_institution_id", "fuel_transactions", type_="foreignkey")
    op.drop_index("ix_fuel_transactions_institution_id", table_name="fuel_transactions")
    op.drop_column("fuel_transactions", "institution_id")

    op.drop_constraint("fk_stations_institution_id", "stations", type_="foreignkey")
    op.drop_index("ix_stations_institution_id", table_name="stations")
    op.drop_column("stations", "institution_id")

    op.drop_constraint("fk_vehicles_institution_id", "vehicles", type_="foreignkey")
    op.drop_index("ix_vehicles_institution_id", table_name="vehicles")
    op.drop_column("vehicles", "institution_id")

    op.drop_constraint("fk_users_institution_id", "users", type_="foreignkey")
    op.drop_index("ix_users_institution_id", table_name="users")
    op.drop_column("users", "institution_id")

    op.drop_index("ix_institutions_code", table_name="institutions")
    op.drop_index("ix_institutions_name", table_name="institutions")
    op.drop_index("ix_institutions_id", table_name="institutions")
    op.drop_table("institutions")
