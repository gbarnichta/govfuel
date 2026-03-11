from datetime import datetime

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.station import FuelStation
from app.models.user import User
from app.schemas.station import FuelStationCreate, FuelStationUpdate
from app.services.audit import snapshot_model, write_audit_log

STATION_AUDIT_FIELDS = [
    "id",
    "station_code",
    "station_name",
    "brand",
    "address",
    "region",
    "gps_lat",
    "gps_lon",
    "is_active",
    "deleted_at",
]


def list_stations(db: Session, include_deleted: bool = False) -> list[FuelStation]:
    query = db.query(FuelStation)
    if not include_deleted:
        query = query.filter(FuelStation.deleted_at.is_(None))
    return query.order_by(FuelStation.id.desc()).all()


def get_station_or_404(db: Session, station_id: int, include_deleted: bool = False) -> FuelStation:
    query = db.query(FuelStation).filter(FuelStation.id == station_id)
    if not include_deleted:
        query = query.filter(FuelStation.deleted_at.is_(None))
    station = query.first()
    if not station:
        raise HTTPException(status_code=404, detail="Fuel station not found")
    return station


def create_station(db: Session, payload: FuelStationCreate, actor: User, request_id: str | None) -> FuelStation:
    duplicate = db.query(FuelStation).filter(FuelStation.station_code == payload.station_code).first()
    if duplicate:
        raise HTTPException(status_code=400, detail="Station code already exists")
    duplicate_name = db.query(FuelStation).filter(FuelStation.name == payload.station_name).first()
    if duplicate_name:
        raise HTTPException(status_code=400, detail="Station name already exists")

    data = payload.model_dump()
    data["name"] = payload.station_name
    data["location"] = payload.address
    data["institution_id"] = payload.institution_id or actor.institution_id
    station = FuelStation(**data)
    db.add(station)
    db.flush()

    write_audit_log(
        db,
        actor_user_id=actor.id,
        entity_type="fuel_station",
        entity_id=station.id,
        action="create",
        before=None,
        after=snapshot_model(station, STATION_AUDIT_FIELDS),
        request_id=request_id,
    )

    db.commit()
    db.refresh(station)
    return station


def update_station(
    db: Session,
    station: FuelStation,
    payload: FuelStationUpdate,
    actor: User,
    request_id: str | None,
) -> FuelStation:
    data = payload.model_dump(exclude_unset=True)
    before = snapshot_model(station, STATION_AUDIT_FIELDS)

    if "station_code" in data and data["station_code"] != station.station_code:
        duplicate = db.query(FuelStation).filter(FuelStation.station_code == data["station_code"]).first()
        if duplicate and duplicate.id != station.id:
            raise HTTPException(status_code=400, detail="Station code already exists")
    if "station_name" in data and data["station_name"] != station.station_name:
        duplicate_name = db.query(FuelStation).filter(FuelStation.name == data["station_name"]).first()
        if duplicate_name and duplicate_name.id != station.id:
            raise HTTPException(status_code=400, detail="Station name already exists")

    for field, value in data.items():
        setattr(station, field, value)
    if any(key in data for key in ("station_name", "address")):
        station.name = station.station_name
        station.location = station.address
    station.updated_at = datetime.utcnow()

    write_audit_log(
        db,
        actor_user_id=actor.id,
        entity_type="fuel_station",
        entity_id=station.id,
        action="update",
        before=before,
        after=snapshot_model(station, STATION_AUDIT_FIELDS),
        request_id=request_id,
    )

    db.commit()
    db.refresh(station)
    return station


def soft_delete_station(db: Session, station: FuelStation, actor: User, request_id: str | None) -> None:
    before = snapshot_model(station, STATION_AUDIT_FIELDS)
    station.deleted_at = datetime.utcnow()
    station.is_active = False
    station.updated_at = datetime.utcnow()

    write_audit_log(
        db,
        actor_user_id=actor.id,
        entity_type="fuel_station",
        entity_id=station.id,
        action="delete",
        before=before,
        after=snapshot_model(station, STATION_AUDIT_FIELDS),
        request_id=request_id,
    )

    db.commit()
