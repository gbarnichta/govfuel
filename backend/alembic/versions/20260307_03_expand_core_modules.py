"""expand core modules schema for vehicles stations transactions and audit logs

Revision ID: 20260307_03
Revises: 20260307_02
Create Date: 2026-03-07 00:30:00
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20260307_03"
down_revision: Union[str, None] = "20260307_02"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("vehicles", sa.Column("vin", sa.String(length=64), nullable=True))
    op.add_column("vehicles", sa.Column("agency_name", sa.String(length=255), nullable=True))
    op.add_column("vehicles", sa.Column("driver_name", sa.String(length=255), nullable=True))
    op.add_column("vehicles", sa.Column("fuel_type", sa.String(length=50), nullable=True))
    op.add_column("vehicles", sa.Column("tank_capacity_liters", sa.Float(), nullable=True))
    op.add_column("vehicles", sa.Column("status", sa.String(length=20), nullable=True))
    op.add_column("vehicles", sa.Column("odometer", sa.Float(), nullable=True))
    op.add_column("vehicles", sa.Column("card_identifier", sa.String(length=100), nullable=True))
    op.add_column("vehicles", sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True))

    op.execute(
        """
        UPDATE vehicles
        SET agency_name = COALESCE(agency_name, 'Unknown Agency'),
            driver_name = COALESCE(driver_name, 'Unassigned Driver'),
            fuel_type = COALESCE(fuel_type, 'diesel'),
            tank_capacity_liters = COALESCE(tank_capacity_liters, 60),
            status = COALESCE(status, 'active'),
            odometer = COALESCE(odometer, 0)
        """
    )

    op.alter_column("vehicles", "agency_name", nullable=False)
    op.alter_column("vehicles", "driver_name", nullable=False)
    op.alter_column("vehicles", "fuel_type", nullable=False)
    op.alter_column("vehicles", "tank_capacity_liters", nullable=False)
    op.alter_column("vehicles", "status", nullable=False)
    op.alter_column("vehicles", "odometer", nullable=False)
    op.create_unique_constraint("uq_vehicles_vin", "vehicles", ["vin"])

    op.add_column("stations", sa.Column("station_code", sa.String(length=50), nullable=True))
    op.add_column("stations", sa.Column("station_name", sa.String(length=255), nullable=True))
    op.add_column("stations", sa.Column("brand", sa.String(length=100), nullable=True))
    op.add_column("stations", sa.Column("address", sa.String(length=255), nullable=True))
    op.add_column("stations", sa.Column("region", sa.String(length=100), nullable=True))
    op.add_column("stations", sa.Column("gps_lat", sa.Float(), nullable=True))
    op.add_column("stations", sa.Column("gps_lon", sa.Float(), nullable=True))
    op.add_column("stations", sa.Column("is_active", sa.Boolean(), nullable=True, server_default=sa.text("true")))
    op.add_column("stations", sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True))

    op.execute(
        """
        UPDATE stations
        SET station_code = COALESCE(station_code, 'ST-' || id::text),
            station_name = COALESCE(station_name, name),
            brand = COALESCE(brand, 'Unknown'),
            address = COALESCE(address, location),
            region = COALESCE(region, 'Unknown'),
            gps_lat = COALESCE(gps_lat, 0),
            gps_lon = COALESCE(gps_lon, 0),
            is_active = COALESCE(is_active, true)
        """
    )

    op.alter_column("stations", "station_code", nullable=False)
    op.alter_column("stations", "station_name", nullable=False)
    op.alter_column("stations", "brand", nullable=False)
    op.alter_column("stations", "address", nullable=False)
    op.alter_column("stations", "region", nullable=False)
    op.alter_column("stations", "gps_lat", nullable=False)
    op.alter_column("stations", "gps_lon", nullable=False)
    op.alter_column("stations", "is_active", nullable=False)
    op.create_unique_constraint("uq_stations_station_code", "stations", ["station_code"])

    op.add_column("fuel_transactions", sa.Column("transaction_uid", sa.String(length=100), nullable=True))
    op.add_column("fuel_transactions", sa.Column("odometer", sa.Float(), nullable=True))
    op.add_column("fuel_transactions", sa.Column("transaction_time", sa.DateTime(timezone=True), nullable=True))
    op.add_column("fuel_transactions", sa.Column("gps_lat", sa.Float(), nullable=True))
    op.add_column("fuel_transactions", sa.Column("gps_lon", sa.Float(), nullable=True))
    op.add_column("fuel_transactions", sa.Column("receipt_number", sa.String(length=100), nullable=True))
    op.add_column("fuel_transactions", sa.Column("receipt_image_url", sa.String(length=500), nullable=True))
    op.add_column("fuel_transactions", sa.Column("status", sa.String(length=20), nullable=True))
    op.add_column("fuel_transactions", sa.Column("rejection_reason", sa.Text(), nullable=True))
    op.add_column("fuel_transactions", sa.Column("fraud_flags_json", sa.Text(), nullable=True))
    op.add_column("fuel_transactions", sa.Column("created_by_user_id", sa.Integer(), nullable=True))
    op.add_column("fuel_transactions", sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True))
    op.create_foreign_key(
        "fk_fuel_transactions_created_by_user_id",
        "fuel_transactions",
        "users",
        ["created_by_user_id"],
        ["id"],
    )

    op.execute(
        """
        UPDATE fuel_transactions
        SET transaction_uid = COALESCE(transaction_uid, 'TX-LEGACY-' || id::text),
            odometer = COALESCE(odometer, 0),
            transaction_time = COALESCE(transaction_time, created_at),
            gps_lat = COALESCE(gps_lat, 0),
            gps_lon = COALESCE(gps_lon, 0),
            status = COALESCE(status, 'approved'),
            created_by_user_id = COALESCE(created_by_user_id, user_id)
        """
    )

    op.alter_column("fuel_transactions", "transaction_uid", nullable=False)
    op.alter_column("fuel_transactions", "odometer", nullable=False)
    op.alter_column("fuel_transactions", "transaction_time", nullable=False)
    op.alter_column("fuel_transactions", "gps_lat", nullable=False)
    op.alter_column("fuel_transactions", "gps_lon", nullable=False)
    op.alter_column("fuel_transactions", "status", nullable=False)
    op.alter_column("fuel_transactions", "created_by_user_id", nullable=False)
    op.create_unique_constraint("uq_fuel_transactions_transaction_uid", "fuel_transactions", ["transaction_uid"])

    op.add_column("audit_logs", sa.Column("actor_user_id", sa.Integer(), nullable=True))
    op.add_column("audit_logs", sa.Column("before_json", sa.Text(), nullable=True))
    op.add_column("audit_logs", sa.Column("after_json", sa.Text(), nullable=True))
    op.add_column("audit_logs", sa.Column("request_id", sa.String(length=100), nullable=True))
    op.create_foreign_key("fk_audit_logs_actor_user_id", "audit_logs", "users", ["actor_user_id"], ["id"])
    op.create_index("ix_audit_logs_request_id", "audit_logs", ["request_id"], unique=False)

    op.execute("UPDATE audit_logs SET actor_user_id = user_id WHERE actor_user_id IS NULL")


def downgrade() -> None:
    op.drop_index("ix_audit_logs_request_id", table_name="audit_logs")
    op.drop_constraint("fk_audit_logs_actor_user_id", "audit_logs", type_="foreignkey")
    op.drop_column("audit_logs", "request_id")
    op.drop_column("audit_logs", "after_json")
    op.drop_column("audit_logs", "before_json")
    op.drop_column("audit_logs", "actor_user_id")

    op.drop_constraint("uq_fuel_transactions_transaction_uid", "fuel_transactions", type_="unique")
    op.drop_constraint("fk_fuel_transactions_created_by_user_id", "fuel_transactions", type_="foreignkey")
    op.drop_column("fuel_transactions", "deleted_at")
    op.drop_column("fuel_transactions", "created_by_user_id")
    op.drop_column("fuel_transactions", "fraud_flags_json")
    op.drop_column("fuel_transactions", "rejection_reason")
    op.drop_column("fuel_transactions", "status")
    op.drop_column("fuel_transactions", "receipt_image_url")
    op.drop_column("fuel_transactions", "receipt_number")
    op.drop_column("fuel_transactions", "gps_lon")
    op.drop_column("fuel_transactions", "gps_lat")
    op.drop_column("fuel_transactions", "transaction_time")
    op.drop_column("fuel_transactions", "odometer")
    op.drop_column("fuel_transactions", "transaction_uid")

    op.drop_constraint("uq_stations_station_code", "stations", type_="unique")
    op.drop_column("stations", "deleted_at")
    op.drop_column("stations", "is_active")
    op.drop_column("stations", "gps_lon")
    op.drop_column("stations", "gps_lat")
    op.drop_column("stations", "region")
    op.drop_column("stations", "address")
    op.drop_column("stations", "brand")
    op.drop_column("stations", "station_name")
    op.drop_column("stations", "station_code")

    op.drop_constraint("uq_vehicles_vin", "vehicles", type_="unique")
    op.drop_column("vehicles", "deleted_at")
    op.drop_column("vehicles", "card_identifier")
    op.drop_column("vehicles", "odometer")
    op.drop_column("vehicles", "status")
    op.drop_column("vehicles", "tank_capacity_liters")
    op.drop_column("vehicles", "fuel_type")
    op.drop_column("vehicles", "driver_name")
    op.drop_column("vehicles", "agency_name")
    op.drop_column("vehicles", "vin")
