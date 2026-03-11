import json
from datetime import datetime

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.fuel_transaction import FuelTransaction
from app.models.station import FuelStation
from app.models.user import User
from app.models.vehicle import Vehicle
from app.schemas.fuel_transaction import FuelTransactionCreate, FuelTransactionUpdate
from app.services.audit import snapshot_model, write_audit_log
import app.services.fraud_service as fraud_service_module

TRANSACTION_AUDIT_FIELDS = [
    "id",
    "transaction_uid",
    "vehicle_id",
    "station_id",
    "liters",
    "price_per_liter",
    "total_amount",
    "odometer",
    "transaction_time",
    "gps_lat",
    "gps_lon",
    "receipt_number",
    "receipt_image_url",
    "status",
    "rejection_reason",
    "fraud_flags_json",
    "created_by_user_id",
    "deleted_at",
]


def _validate_transaction_rules(*, vehicle: Vehicle, station: FuelStation, liters: float) -> None:
    if station.deleted_at is not None or not station.is_active:
        raise HTTPException(status_code=400, detail="Transaction rejected: station is inactive")

    if vehicle.deleted_at is not None or vehicle.status != "active":
        raise HTTPException(status_code=400, detail="Transaction rejected: vehicle is not active")

    if liters > vehicle.tank_capacity_liters * 1.1:
        raise HTTPException(status_code=400, detail="Transaction rejected: liters exceed allowed tank threshold")


def _validate_status_payload(status: str, rejection_reason: str | None) -> None:
    if status == "rejected" and not rejection_reason:
        raise HTTPException(status_code=400, detail="Rejection reason is required when status is rejected")


def _get_vehicle_and_station_or_400(db: Session, vehicle_id: int, station_id: int) -> tuple[Vehicle, FuelStation]:
    vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
    station = db.query(FuelStation).filter(FuelStation.id == station_id).first()
    if not vehicle or not station:
        raise HTTPException(status_code=400, detail="Invalid vehicle or station")
    return vehicle, station


def _append_fraud_flag_if_needed(db: Session, tx: FuelTransaction, vehicle_id: int, odometer: float) -> None:
    latest = (
        db.query(FuelTransaction)
        .filter(FuelTransaction.vehicle_id == vehicle_id, FuelTransaction.deleted_at.is_(None), FuelTransaction.id != tx.id)
        .order_by(FuelTransaction.transaction_time.desc(), FuelTransaction.id.desc())
        .first()
    )

    flags: list[str] = []
    if tx.fraud_flags_json:
        try:
            parsed = json.loads(tx.fraud_flags_json)
            if isinstance(parsed, list):
                flags = [str(item) for item in parsed]
        except json.JSONDecodeError:
            flags = []

    if latest and odometer < latest.odometer:
        flags.append("odometer_regression")

    tx.fraud_flags_json = json.dumps(sorted(set(flags))) if flags else None


def list_transactions(db: Session, user: User, include_deleted: bool = False) -> list[FuelTransaction]:
    query = db.query(FuelTransaction)
    if not include_deleted:
        query = query.filter(FuelTransaction.deleted_at.is_(None))
    if not user.is_admin:
        query = query.filter(FuelTransaction.created_by_user_id == user.id)
    return query.order_by(FuelTransaction.id.desc()).all()


def get_transaction_or_404(
    db: Session,
    transaction_id: int,
    user: User,
    include_deleted: bool = False,
) -> FuelTransaction:
    query = db.query(FuelTransaction).filter(FuelTransaction.id == transaction_id)
    if not include_deleted:
        query = query.filter(FuelTransaction.deleted_at.is_(None))
    if not user.is_admin:
        query = query.filter(FuelTransaction.created_by_user_id == user.id)

    tx = query.first()
    if not tx:
        raise HTTPException(status_code=404, detail="Fuel transaction not found")
    return tx


def create_transaction(db: Session, payload: FuelTransactionCreate, actor: User, request_id: str | None) -> FuelTransaction:
    duplicate_uid = db.query(FuelTransaction).filter(FuelTransaction.transaction_uid == payload.transaction_uid).first()
    if duplicate_uid:
        raise HTTPException(status_code=400, detail="Transaction UID already exists")

    vehicle, station = _get_vehicle_and_station_or_400(db, payload.vehicle_id, payload.station_id)
    _validate_transaction_rules(vehicle=vehicle, station=station, liters=payload.liters)
    _validate_status_payload(payload.status, payload.rejection_reason)

    tx = FuelTransaction(
        **payload.model_dump(),
        total_amount=payload.liters * payload.price_per_liter,
        institution_id=vehicle.institution_id or actor.institution_id,
        user_id=actor.id,
        created_by_user_id=actor.id,
    )
    db.add(tx)
    db.flush()

    sync_alerts, _ = fraud_service_module.evaluate_synchronous(
        db,
        vehicle_id=tx.vehicle_id,
        station_id=tx.station_id,
        liters=tx.liters,
        price_per_liter=tx.price_per_liter,
        odometer=tx.odometer,
        transaction_time=tx.transaction_time,
    )
    fraud_service_module.create_alerts_for_transaction(
        db,
        transaction=tx,
        alerts=sync_alerts,
        actor_user_id=actor.id,
        request_id=request_id,
    )

    write_audit_log(
        db,
        actor_user_id=actor.id,
        entity_type="fuel_transaction",
        entity_id=tx.id,
        action="create",
        before=None,
        after=snapshot_model(tx, TRANSACTION_AUDIT_FIELDS),
        request_id=request_id,
    )

    db.commit()
    db.refresh(tx)
    return tx


def update_transaction(
    db: Session,
    tx: FuelTransaction,
    payload: FuelTransactionUpdate,
    actor: User,
    request_id: str | None,
) -> FuelTransaction:
    data = payload.model_dump(exclude_unset=True)
    before = snapshot_model(tx, TRANSACTION_AUDIT_FIELDS)

    if "transaction_uid" in data and data["transaction_uid"] != tx.transaction_uid:
        duplicate_uid = db.query(FuelTransaction).filter(FuelTransaction.transaction_uid == data["transaction_uid"]).first()
        if duplicate_uid and duplicate_uid.id != tx.id:
            raise HTTPException(status_code=400, detail="Transaction UID already exists")

    vehicle_id = data.get("vehicle_id", tx.vehicle_id)
    station_id = data.get("station_id", tx.station_id)
    liters = data.get("liters", tx.liters)

    vehicle, station = _get_vehicle_and_station_or_400(db, vehicle_id, station_id)
    _validate_transaction_rules(vehicle=vehicle, station=station, liters=liters)

    status = data.get("status", tx.status)
    rejection_reason = data.get("rejection_reason", tx.rejection_reason)
    _validate_status_payload(status, rejection_reason)

    for field, value in data.items():
        setattr(tx, field, value)

    tx.total_amount = tx.liters * tx.price_per_liter
    tx.updated_at = datetime.utcnow()
    _append_fraud_flag_if_needed(db, tx, tx.vehicle_id, tx.odometer)

    write_audit_log(
        db,
        actor_user_id=actor.id,
        entity_type="fuel_transaction",
        entity_id=tx.id,
        action="update",
        before=before,
        after=snapshot_model(tx, TRANSACTION_AUDIT_FIELDS),
        request_id=request_id,
    )

    db.commit()
    db.refresh(tx)
    return tx


def soft_delete_transaction(db: Session, tx: FuelTransaction, actor: User, request_id: str | None) -> None:
    before = snapshot_model(tx, TRANSACTION_AUDIT_FIELDS)
    tx.deleted_at = datetime.utcnow()
    tx.status = "reversed"
    tx.updated_at = datetime.utcnow()

    write_audit_log(
        db,
        actor_user_id=actor.id,
        entity_type="fuel_transaction",
        entity_id=tx.id,
        action="delete",
        before=before,
        after=snapshot_model(tx, TRANSACTION_AUDIT_FIELDS),
        request_id=request_id,
    )

    db.commit()
