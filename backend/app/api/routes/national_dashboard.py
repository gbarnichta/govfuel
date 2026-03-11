from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin
from app.db.session import get_db
from app.models.fuel_transaction import FuelTransaction
from app.models.station import FuelStation
from app.models.user import User
from app.models.vehicle import Vehicle
from app.services.monitoring_service import consumption_by_institution, national_summary

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/national-summary")
def dashboard_national_summary(db: Session = Depends(get_db), _: User = Depends(get_current_admin)) -> dict:
    return national_summary(db)


@router.get("/consumption-by-institution")
def dashboard_consumption_by_institution(db: Session = Depends(get_db), _: User = Depends(get_current_admin)) -> list[dict]:
    return consumption_by_institution(db)


@router.get("/consumption-by-station")
def dashboard_consumption_by_station(db: Session = Depends(get_db), _: User = Depends(get_current_admin)) -> list[dict]:
    rows = (
        db.query(
            FuelStation.station_code,
            FuelStation.station_name,
            func.count(FuelTransaction.id).label("transacciones"),
            func.coalesce(func.sum(FuelTransaction.liters), 0.0).label("litros"),
            func.coalesce(func.sum(FuelTransaction.total_amount), 0.0).label("monto"),
        )
        .join(FuelTransaction, FuelTransaction.station_id == FuelStation.id)
        .filter(FuelTransaction.deleted_at.is_(None), FuelStation.deleted_at.is_(None))
        .group_by(FuelStation.id)
        .order_by(func.sum(FuelTransaction.total_amount).desc())
        .limit(20)
        .all()
    )
    return [
        {
            "station_code": row.station_code,
            "station_name": row.station_name,
            "transacciones": int(row.transacciones),
            "litros": float(row.litros),
            "monto_dop": float(row.monto),
        }
        for row in rows
    ]


@router.get("/pilot/summary")
def pilot_summary(db: Session = Depends(get_db), _: User = Depends(get_current_admin)) -> dict:
    active_vehicles = db.query(func.count(Vehicle.id)).filter(Vehicle.deleted_at.is_(None), Vehicle.status == "active").scalar() or 0
    active_stations = (
        db.query(func.count(FuelStation.id))
        .filter(FuelStation.deleted_at.is_(None), FuelStation.is_active.is_(True))
        .scalar()
        or 0
    )
    approved = db.query(func.count(FuelTransaction.id)).filter(FuelTransaction.deleted_at.is_(None), FuelTransaction.status == "approved").scalar() or 0
    rejected = db.query(func.count(FuelTransaction.id)).filter(FuelTransaction.deleted_at.is_(None), FuelTransaction.status == "rejected").scalar() or 0
    liters = (
        db.query(func.coalesce(func.sum(FuelTransaction.liters), 0.0))
        .filter(FuelTransaction.deleted_at.is_(None))
        .scalar()
        or 0.0
    )
    spend = (
        db.query(func.coalesce(func.sum(FuelTransaction.total_amount), 0.0))
        .filter(FuelTransaction.deleted_at.is_(None))
        .scalar()
        or 0.0
    )

    return {
        "autorizaciones_aprobadas": int(approved),
        "rechazos": int(rejected),
        "litros_consumidos": float(liters),
        "gasto_total_dop": float(spend),
        "estaciones_activas": int(active_stations),
        "vehiculos_activos": int(active_vehicles),
    }
