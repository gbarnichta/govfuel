from datetime import datetime

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.vehicle import Vehicle
from app.schemas.vehicle import VehicleCreate, VehicleUpdate
from app.services.audit import snapshot_model, write_audit_log

VEHICLE_AUDIT_FIELDS = [
    "id",
    "plate_number",
    "vin",
    "agency_name",
    "driver_name",
    "fuel_type",
    "tank_capacity_liters",
    "status",
    "odometer",
    "card_identifier",
    "deleted_at",
]


def list_vehicles(db: Session, include_deleted: bool = False) -> list[Vehicle]:
    query = db.query(Vehicle)
    if not include_deleted:
        query = query.filter(Vehicle.deleted_at.is_(None))
    return query.order_by(Vehicle.id.desc()).all()


def get_vehicle_or_404(db: Session, vehicle_id: int, include_deleted: bool = False) -> Vehicle:
    query = db.query(Vehicle).filter(Vehicle.id == vehicle_id)
    if not include_deleted:
        query = query.filter(Vehicle.deleted_at.is_(None))
    vehicle = query.first()
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    return vehicle


def create_vehicle(db: Session, payload: VehicleCreate, actor: User, request_id: str | None) -> Vehicle:
    duplicate_plate = db.query(Vehicle).filter(Vehicle.plate_number == payload.plate_number).first()
    if duplicate_plate:
        raise HTTPException(status_code=400, detail="Plate number already exists")

    if payload.vin:
        duplicate_vin = db.query(Vehicle).filter(Vehicle.vin == payload.vin).first()
        if duplicate_vin:
            raise HTTPException(status_code=400, detail="VIN already exists")

    data = payload.model_dump()
    data["model"] = f"{payload.agency_name} / {payload.fuel_type}"
    data["user_id"] = actor.id
    data["institution_id"] = payload.institution_id or actor.institution_id
    vehicle = Vehicle(**data)
    db.add(vehicle)
    db.flush()

    write_audit_log(
        db,
        actor_user_id=actor.id,
        entity_type="vehicle",
        entity_id=vehicle.id,
        action="create",
        before=None,
        after=snapshot_model(vehicle, VEHICLE_AUDIT_FIELDS),
        request_id=request_id,
    )

    db.commit()
    db.refresh(vehicle)
    return vehicle


def update_vehicle(db: Session, vehicle: Vehicle, payload: VehicleUpdate, actor: User, request_id: str | None) -> Vehicle:
    data = payload.model_dump(exclude_unset=True)
    before = snapshot_model(vehicle, VEHICLE_AUDIT_FIELDS)

    if "plate_number" in data and data["plate_number"] != vehicle.plate_number:
        duplicate_plate = db.query(Vehicle).filter(Vehicle.plate_number == data["plate_number"]).first()
        if duplicate_plate and duplicate_plate.id != vehicle.id:
            raise HTTPException(status_code=400, detail="Plate number already exists")

    if "vin" in data and data["vin"] and data["vin"] != vehicle.vin:
        duplicate_vin = db.query(Vehicle).filter(Vehicle.vin == data["vin"]).first()
        if duplicate_vin and duplicate_vin.id != vehicle.id:
            raise HTTPException(status_code=400, detail="VIN already exists")

    for field, value in data.items():
        setattr(vehicle, field, value)
    if any(key in data for key in ("agency_name", "fuel_type")):
        vehicle.model = f"{vehicle.agency_name} / {vehicle.fuel_type}"
    vehicle.updated_at = datetime.utcnow()

    write_audit_log(
        db,
        actor_user_id=actor.id,
        entity_type="vehicle",
        entity_id=vehicle.id,
        action="update",
        before=before,
        after=snapshot_model(vehicle, VEHICLE_AUDIT_FIELDS),
        request_id=request_id,
    )

    db.commit()
    db.refresh(vehicle)
    return vehicle


def soft_delete_vehicle(db: Session, vehicle: Vehicle, actor: User, request_id: str | None) -> None:
    before = snapshot_model(vehicle, VEHICLE_AUDIT_FIELDS)
    vehicle.deleted_at = datetime.utcnow()
    vehicle.status = "retired"
    vehicle.updated_at = datetime.utcnow()

    write_audit_log(
        db,
        actor_user_id=actor.id,
        entity_type="vehicle",
        entity_id=vehicle.id,
        action="delete",
        before=before,
        after=snapshot_model(vehicle, VEHICLE_AUDIT_FIELDS),
        request_id=request_id,
    )

    db.commit()
