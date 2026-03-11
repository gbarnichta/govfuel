import uuid
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.db.session import SessionLocal
from app.models.fuel_policy import FuelPolicy
from app.models.fuel_transaction import FuelTransaction
from app.models.institution import Institution
from app.models.station import FuelStation
from app.models.user import User
from app.models.vehicle import Vehicle


def ensure_default_institution(db: Session) -> Institution:
    institution = db.query(Institution).filter(Institution.code == "MOPC").first()
    if institution:
        return institution

    institution = Institution(
        name="Ministerio de Obras Publicas y Comunicaciones",
        code="MOPC",
        type="ministerio",
        province="Distrito Nacional",
        municipality="Santo Domingo",
        is_pilot=True,
        is_active=True,
    )
    db.add(institution)
    db.flush()
    return institution


def ensure_bootstrap_admin(db: Session, institution_id: int | None) -> User:
    admin = db.query(User).filter(User.email == "admin@govfuel.com").first()
    if admin:
        if not admin.is_fraud_reviewer:
            admin.is_fraud_reviewer = True
        if not admin.institution_id:
            admin.institution_id = institution_id
        db.flush()
        return admin

    admin = User(
        email="admin@govfuel.com",
        full_name="Administrador GovFuel",
        hashed_password=get_password_hash("admin123"),
        institution_id=institution_id,
        is_admin=True,
        is_fraud_reviewer=True,
    )
    db.add(admin)
    db.flush()
    return admin


def seed_data(db: Session) -> None:
    institution = ensure_default_institution(db)
    admin = ensure_bootstrap_admin(db, institution.id)

    default_policy = db.query(FuelPolicy).filter(FuelPolicy.name == "Politica Base Institucional").first()
    if not default_policy:
        db.add(
            FuelPolicy(
                name="Politica Base Institucional",
                agency_name="MOPC",
                vehicle_id=None,
                max_liters_per_txn=90,
                max_amount_per_txn=20000,
                max_txns_per_day=6,
                allowed_start_hour=6,
                allowed_end_hour=22,
                allowed_regions_json='["distrito nacional","santo domingo"]',
                is_active=True,
            )
        )
        db.flush()

    operator = (
        db.query(User)
        .filter(User.email.in_(["operador@govfuel.gob.do", "operator@govfuel.local"]))
        .order_by(User.id.desc())
        .first()
    )
    if not operator:
        operator = User(
            email="operador@govfuel.gob.do",
            full_name="Operador Institucional",
            hashed_password=get_password_hash("operator123"),
            institution_id=institution.id,
            is_admin=False,
            is_fraud_reviewer=False,
        )
        db.add(operator)
        db.flush()
    elif not operator.institution_id:
        operator.institution_id = institution.id
        db.flush()

    station_templates = [
        {
            "name": "Estacion Central",
            "location": "Av. 27 de Febrero, Santo Domingo",
            "station_code": "ST-CENTRAL",
            "station_name": "Estacion Central",
            "brand": "GovFuel RD",
            "address": "Av. 27 de Febrero, Santo Domingo",
            "region": "Distrito Nacional",
            "gps_lat": 18.4861,
            "gps_lon": -69.9312,
        },
        {
            "name": "Estacion Norte",
            "location": "Autopista Duarte, Santo Domingo Norte",
            "station_code": "ST-NORTE",
            "station_name": "Estacion Norte",
            "brand": "GovFuel RD",
            "address": "Autopista Duarte, Santo Domingo Norte",
            "region": "Santo Domingo",
            "gps_lat": 18.5204,
            "gps_lon": -69.9550,
        },
    ]
    for station_data in station_templates:
        exists = db.query(FuelStation).filter(FuelStation.station_code == station_data["station_code"]).first()
        if exists:
            continue
        db.add(
            FuelStation(
                institution_id=institution.id,
                is_active=True,
                **station_data,
            )
        )
    db.flush()

    vehicle_templates = [
        {
            "plate_number": "GOV-001",
            "model": "Toyota Hilux",
            "vin": "1HGBH41JXMN109186",
            "agency_name": "MOPC",
            "driver_name": "Jose Perez",
            "fuel_type": "diesel",
            "tank_capacity_liters": 75,
            "status": "active",
            "odometer": 120000,
            "card_identifier": "CARD-001",
        },
        {
            "plate_number": "GOV-002",
            "model": "Nissan Frontier",
            "vin": "2FTRX18W1XCA01234",
            "agency_name": "MOPC",
            "driver_name": "Maria Diaz",
            "fuel_type": "gasoline",
            "tank_capacity_liters": 65,
            "status": "active",
            "odometer": 86000,
            "card_identifier": "CARD-002",
        },
    ]
    for vehicle_data in vehicle_templates:
        exists = db.query(Vehicle).filter(Vehicle.plate_number == vehicle_data["plate_number"]).first()
        if exists:
            continue
        db.add(
            Vehicle(
                user_id=operator.id,
                institution_id=institution.id,
                **vehicle_data,
            )
        )
    db.flush()

    existing_tx = db.query(FuelTransaction).filter(FuelTransaction.transaction_uid.like("TX-DEMO-%")).first()
    if not existing_tx:
        first_vehicle = db.query(Vehicle).filter(Vehicle.plate_number == "GOV-001").first()
        first_station = db.query(FuelStation).filter(FuelStation.station_code == "ST-CENTRAL").first()
        if first_vehicle and first_station:
            tx = FuelTransaction(
                transaction_uid=f"TX-DEMO-{uuid.uuid4().hex[:6].upper()}",
                vehicle_id=first_vehicle.id,
                station_id=first_station.id,
                institution_id=institution.id,
                user_id=admin.id,
                liters=40.0,
                price_per_liter=290.0,
                total_amount=11600.0,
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
