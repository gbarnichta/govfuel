import socket
from datetime import datetime, timedelta
from urllib.parse import urlparse

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.fraud_alert import FraudAlert
from app.models.fuel_transaction import FuelTransaction
from app.models.security_event import SecurityEvent
from app.models.station import FuelStation
from app.models.vehicle import Vehicle


def _tcp_health(host: str, port: int, timeout: float = 0.5) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def _service_status_from_url(url: str, default_port: int) -> dict:
    parsed = urlparse(url)
    host = parsed.hostname or "localhost"
    port = parsed.port or default_port
    ok = _tcp_health(host, port)
    return {
        "host": host,
        "port": port,
        "estado": "ok" if ok else "error",
    }


def get_service_health() -> dict:
    return {
        "base_datos": _service_status_from_url(settings.database_url, 5432),
        "redis": _service_status_from_url(settings.redis_url, 6379),
        "kafka": _service_status_from_url(f"kafka://{settings.kafka_bootstrap_servers}", 9092),
    }


def national_summary(db: Session) -> dict:
    active_vehicles = db.query(func.count(Vehicle.id)).filter(Vehicle.deleted_at.is_(None), Vehicle.status == "active").scalar() or 0
    active_stations = db.query(func.count(FuelStation.id)).filter(FuelStation.deleted_at.is_(None), FuelStation.is_active.is_(True)).scalar() or 0

    tx_query = db.query(FuelTransaction).filter(FuelTransaction.deleted_at.is_(None))
    total_transactions = tx_query.count()
    liters = tx_query.with_entities(func.coalesce(func.sum(FuelTransaction.liters), 0.0)).scalar() or 0.0
    spend = tx_query.with_entities(func.coalesce(func.sum(FuelTransaction.total_amount), 0.0)).scalar() or 0.0

    since = datetime.utcnow() - timedelta(minutes=1)
    tpm = tx_query.filter(FuelTransaction.created_at >= since).count()

    open_fraud = (
        db.query(func.count(FraudAlert.id))
        .filter(FraudAlert.status.in_(["open", "reviewed"]))
        .scalar()
        or 0
    )

    return {
        "vehiculos_activos": active_vehicles,
        "estaciones_activas": active_stations,
        "litros_consumidos": float(liters),
        "gasto_total_dop": float(spend),
        "transacciones_totales": total_transactions,
        "transacciones_por_minuto": tpm,
        "alertas_fraude_abiertas": open_fraud,
    }


def consumption_by_institution(db: Session) -> list[dict]:
    rows = (
        db.query(
            Vehicle.agency_name.label("institucion"),
            func.count(FuelTransaction.id).label("transacciones"),
            func.coalesce(func.sum(FuelTransaction.liters), 0.0).label("litros"),
            func.coalesce(func.sum(FuelTransaction.total_amount), 0.0).label("monto"),
        )
        .join(FuelTransaction, FuelTransaction.vehicle_id == Vehicle.id)
        .filter(FuelTransaction.deleted_at.is_(None), Vehicle.deleted_at.is_(None))
        .group_by(Vehicle.agency_name)
        .order_by(func.sum(FuelTransaction.total_amount).desc())
        .limit(20)
        .all()
    )
    return [
        {
            "institucion": row.institucion,
            "transacciones": int(row.transacciones),
            "litros": float(row.litros),
            "monto_dop": float(row.monto),
        }
        for row in rows
    ]


def recent_security_errors(db: Session) -> list[dict]:
    items = (
        db.query(SecurityEvent)
        .filter(SecurityEvent.severity.in_(["high", "critical"]))
        .order_by(SecurityEvent.created_at.desc())
        .limit(20)
        .all()
    )

    return [
        {
            "id": item.id,
            "evento": item.event_type,
            "ruta": item.path,
            "resultado": item.outcome,
            "fecha": item.created_at.isoformat(),
        }
        for item in items
    ]
