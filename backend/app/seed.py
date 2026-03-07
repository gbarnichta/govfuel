import uuid
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.db.session import SessionLocal
from app.models.fuel_policy import FuelPolicy
from app.models.fuel_transaction import FuelTransaction
from app.models.station import FuelStation
from app.models.user import User
from app.models.vehicle import Vehicle


def ensure_bootstrap_admin(db: Session) -> User:
    admin = db.query(User).filter(User.email == "admin@govfuel.com").first()
    if admin:
        if not admin.is_fraud_reviewer:
            admin.is_fraud_reviewer = True
            db.flush()
        return admin

    admin = User(
        email="admin@govfuel.com",
        full_name="Bootstrap Admin",
        hashed_password=get_password_hash("admin123"),
        is_admin=True,
        is_fraud_reviewer=True,
    )
    db.add(admin)
    db.flush()
    return admin


def seed_data(db: Session) -> None:
    admin = ensure_bootstrap_admin(db)

    default_policy = db.query(FuelPolicy).filter(FuelPolicy.name == "Default Agency Policy").first()
    if not default_policy:
        db.add(
            FuelPolicy(
                name="Default Agency Policy",
                agency_name="Health Agency",
                vehicle_id=None,
                max_liters_per_txn=90,
                max_amount_per_txn=200,
                max_txns_per_day=5,
                allowed_start_hour=6,
                allowed_end_hour=22,
                allowed_regions_json='["metro","downtown","north district"]',
                is_active=True,
            )
        )
        db.flush()

    if db.query(User).filter(User.email == "operator@govfuel.local").first():
        db.commit()
        return

    operator = User(
        email="operator@govfuel.local",
        full_name="Operator User",
        hashed_password=get_password_hash("operator123"),
        is_admin=False,
        is_fraud_reviewer=False,
    )
    db.add(operator)
    db.flush()

    stations = [
        FuelStation(
            name="Central Station",
            location="100 Main Ave",
            station_code="ST-CENTRAL",
            station_name="Central Station",
            brand="GovFuel",
            address="100 Main Ave",
            region="Downtown",
            gps_lat=18.4861,
            gps_lon=-69.9312,
            is_active=True,
        ),
        FuelStation(
            name="North Station",
            location="500 North Blvd",
            station_code="ST-NORTH",
            station_name="North Station",
            brand="GovFuel",
            address="500 North Blvd",
            region="North District",
            gps_lat=18.5204,
            gps_lon=-69.9550,
            is_active=True,
        ),
    ]
    db.add_all(stations)
    db.flush()

    vehicles = [
        Vehicle(
            plate_number="GOV-001",
            model="Toyota Hilux",
            user_id=operator.id,
            vin="1HGBH41JXMN109186",
            agency_name="Transport Agency",
            driver_name="Jose Perez",
            fuel_type="diesel",
            tank_capacity_liters=75,
            status="active",
            odometer=120000,
            card_identifier="CARD-001",
        ),
        Vehicle(
            plate_number="GOV-002",
            model="Nissan Frontier",
            user_id=operator.id,
            vin="2FTRX18W1XCA01234",
            agency_name="Public Works",
            driver_name="Maria Diaz",
            fuel_type="gasoline",
            tank_capacity_liters=65,
            status="active",
            odometer=86000,
            card_identifier="CARD-002",
        ),
    ]
    db.add_all(vehicles)
    db.flush()

    tx = FuelTransaction(
        transaction_uid=f"TX-{uuid.uuid4().hex[:10].upper()}",
        vehicle_id=vehicles[0].id,
        station_id=stations[0].id,
        user_id=admin.id,
        liters=40.0,
        price_per_liter=1.25,
        total_amount=50.0,
        odometer=120040,
        transaction_time=datetime.now(timezone.utc),
        gps_lat=18.4861,
        gps_lon=-69.9312,
        status="approved",
        created_by_user_id=admin.id,
    )
    db.add(tx)
    db.commit()


def main() -> None:
    db = SessionLocal()
    try:
        seed_data(db)
    finally:
        db.close()


if __name__ == "__main__":
    main()
