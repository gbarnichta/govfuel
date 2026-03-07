import json
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models.fraud_alert import FraudAlert
from app.models.fuel_policy import FuelPolicy
from app.models.fuel_transaction import FuelTransaction
from app.models.station import FuelStation
from app.models.vehicle import Vehicle
from app.services.audit import write_audit_log

SEVERITY_LOW = "low"
SEVERITY_MEDIUM = "medium"
SEVERITY_HIGH = "high"
SEVERITY_CRITICAL = "critical"

RULE_TANK_TOLERANCE_EXCEEDED = "LITERS_TANK_TOLERANCE_EXCEEDED"
RULE_INACTIVE_VEHICLE = "INACTIVE_VEHICLE"
RULE_INACTIVE_STATION = "INACTIVE_STATION"
RULE_ODOMETER_LOWER_THAN_PREVIOUS = "ODOMETER_LOWER_THAN_PREVIOUS"
RULE_DUPLICATE_SHORT_WINDOW = "DUPLICATE_TXN_SHORT_WINDOW"
RULE_TOO_MANY_TXN_ONE_DAY = "TOO_MANY_TXNS_ONE_DAY"
RULE_OUTSIDE_ALLOWED_TIME_WINDOW = "OUTSIDE_ALLOWED_TIME_WINDOW"
RULE_OUTSIDE_ALLOWED_REGION = "OUTSIDE_ALLOWED_REGION"

RULE_SUSPICIOUS_STATION_CONCENTRATION = "SUSPICIOUS_STATION_CONCENTRATION"
RULE_REPEATED_BORDERLINE_OVER_LIMIT = "REPEATED_BORDERLINE_OVER_LIMIT"
RULE_UNUSUAL_CONSUMPTION_TREND = "UNUSUAL_FUEL_CONSUMPTION_TREND"
RULE_IMPOSSIBLE_ODOMETER_PROGRESSION = "IMPOSSIBLE_ODOMETER_PROGRESSION"


def _parse_json_list(value: str | None) -> list[str]:
    if not value:
        return []
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError:
        return []
    if not isinstance(parsed, list):
        return []
    return [str(item) for item in parsed]


def _merge_flags(transaction: FuelTransaction, new_flags: list[str]) -> None:
    current = _parse_json_list(transaction.fraud_flags_json)
    merged = sorted(set(current + new_flags))
    transaction.fraud_flags_json = json.dumps(merged) if merged else None


def _policy_match_score(policy: FuelPolicy) -> int:
    score = 0
    if policy.vehicle_id is not None:
        score += 2
    if policy.agency_name is not None:
        score += 1
    return score


def _find_matching_policy(db: Session, vehicle: Vehicle) -> FuelPolicy | None:
    policies = (
        db.query(FuelPolicy)
        .filter(FuelPolicy.is_active.is_(True))
        .filter((FuelPolicy.vehicle_id.is_(None)) | (FuelPolicy.vehicle_id == vehicle.id))
        .filter((FuelPolicy.agency_name.is_(None)) | (FuelPolicy.agency_name == vehicle.agency_name))
        .all()
    )
    if not policies:
        return None
    policies.sort(key=lambda p: (_policy_match_score(p), p.id), reverse=True)
    return policies[0]


def _in_allowed_hours(tx_time: datetime, start_hour: int | None, end_hour: int | None) -> bool:
    if start_hour is None or end_hour is None:
        return True
    hour = tx_time.hour
    if start_hour <= end_hour:
        return start_hour <= hour <= end_hour
    return hour >= start_hour or hour <= end_hour


def _rule(code: str, severity: str, message: str) -> dict:
    return {"rule_code": code, "severity": severity, "message": message}


def evaluate_synchronous(
    db: Session,
    *,
    vehicle_id: int,
    station_id: int,
    liters: float,
    price_per_liter: float,
    odometer: float,
    transaction_time: datetime,
) -> tuple[list[dict], list[str]]:
    alerts: list[dict] = []
    flags: list[str] = []

    vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
    station = db.query(FuelStation).filter(FuelStation.id == station_id).first()

    if not vehicle or vehicle.deleted_at is not None or vehicle.status != "active":
        alerts.append(_rule(RULE_INACTIVE_VEHICLE, SEVERITY_CRITICAL, "Vehicle is inactive or unavailable"))

    if not station or station.deleted_at is not None or not station.is_active:
        alerts.append(_rule(RULE_INACTIVE_STATION, SEVERITY_HIGH, "Station is inactive or unavailable"))

    if vehicle and liters > vehicle.tank_capacity_liters * 1.1:
        alerts.append(
            _rule(
                RULE_TANK_TOLERANCE_EXCEEDED,
                SEVERITY_HIGH,
                "Fuel liters exceed vehicle tank capacity tolerance",
            )
        )

    if vehicle:
        previous = (
            db.query(FuelTransaction)
            .filter(FuelTransaction.vehicle_id == vehicle.id, FuelTransaction.deleted_at.is_(None))
            .order_by(FuelTransaction.transaction_time.desc(), FuelTransaction.id.desc())
            .first()
        )
        if previous and odometer < previous.odometer:
            alerts.append(
                _rule(
                    RULE_ODOMETER_LOWER_THAN_PREVIOUS,
                    SEVERITY_MEDIUM,
                    "Submitted odometer is lower than previous transaction",
                )
            )

    short_window_start = transaction_time - timedelta(minutes=10)
    duplicate = (
        db.query(FuelTransaction)
        .filter(
            FuelTransaction.vehicle_id == vehicle_id,
            FuelTransaction.station_id == station_id,
            FuelTransaction.deleted_at.is_(None),
            FuelTransaction.status != "reversed",
            FuelTransaction.transaction_time >= short_window_start,
            FuelTransaction.transaction_time <= transaction_time,
        )
        .first()
    )
    if duplicate:
        alerts.append(
            _rule(
                RULE_DUPLICATE_SHORT_WINDOW,
                SEVERITY_HIGH,
                "Possible duplicate transaction in short time window",
            )
        )

    day_start = transaction_time.replace(hour=0, minute=0, second=0, microsecond=0)
    day_end = transaction_time.replace(hour=23, minute=59, second=59, microsecond=999999)
    day_count = (
        db.query(FuelTransaction)
        .filter(
            FuelTransaction.vehicle_id == vehicle_id,
            FuelTransaction.deleted_at.is_(None),
            FuelTransaction.status != "reversed",
            FuelTransaction.transaction_time >= day_start,
            FuelTransaction.transaction_time <= day_end,
        )
        .count()
    )

    policy = _find_matching_policy(db, vehicle) if vehicle else None
    max_txns_per_day = policy.max_txns_per_day if policy else 6
    if day_count >= max_txns_per_day:
        alerts.append(
            _rule(
                RULE_TOO_MANY_TXN_ONE_DAY,
                SEVERITY_MEDIUM,
                "Vehicle exceeds expected transactions per day",
            )
        )

    if policy and not _in_allowed_hours(transaction_time, policy.allowed_start_hour, policy.allowed_end_hour):
        alerts.append(
            _rule(
                RULE_OUTSIDE_ALLOWED_TIME_WINDOW,
                SEVERITY_MEDIUM,
                "Transaction time is outside policy allowed window",
            )
        )

    if policy and policy.allowed_regions_json and station:
        allowed_regions = [item.strip().lower() for item in _parse_json_list(policy.allowed_regions_json)]
        if allowed_regions and station.region.lower() not in allowed_regions:
            alerts.append(
                _rule(
                    RULE_OUTSIDE_ALLOWED_REGION,
                    SEVERITY_HIGH,
                    "Transaction station region is outside policy allowed regions",
                )
            )

    flags = [item["rule_code"] for item in alerts]
    return alerts, flags


def create_alerts_for_transaction(
    db: Session,
    *,
    transaction: FuelTransaction,
    alerts: list[dict],
    actor_user_id: int,
    request_id: str | None,
) -> list[FraudAlert]:
    created: list[FraudAlert] = []
    if not alerts:
        return created

    for item in alerts:
        existing = (
            db.query(FraudAlert)
            .filter(
                FraudAlert.transaction_id == transaction.id,
                FraudAlert.rule_code == item["rule_code"],
                FraudAlert.status.in_(["open", "reviewed", "confirmed"]),
            )
            .first()
        )
        if existing:
            continue

        alert = FraudAlert(
            transaction_id=transaction.id,
            rule_code=item["rule_code"],
            severity=item["severity"],
            message=item["message"],
            status="open",
        )
        db.add(alert)
        db.flush()
        created.append(alert)

        write_audit_log(
            db,
            actor_user_id=actor_user_id,
            entity_type="fraud_alert",
            entity_id=alert.id,
            action="create",
            before=None,
            after={
                "transaction_id": alert.transaction_id,
                "rule_code": alert.rule_code,
                "severity": alert.severity,
                "status": alert.status,
            },
            request_id=request_id,
        )

    _merge_flags(transaction, [item["rule_code"] for item in alerts])
    return created


def run_async_checks(transaction_id: int, actor_user_id: int | None = None, request_id: str | None = None) -> None:
    db = SessionLocal()
    try:
        tx = db.query(FuelTransaction).filter(FuelTransaction.id == transaction_id).first()
        if not tx or tx.deleted_at is not None:
            return

        vehicle = db.query(Vehicle).filter(Vehicle.id == tx.vehicle_id).first()
        if not vehicle:
            return

        alerts: list[dict] = []

        recent_txs = (
            db.query(FuelTransaction)
            .filter(
                FuelTransaction.vehicle_id == tx.vehicle_id,
                FuelTransaction.deleted_at.is_(None),
                FuelTransaction.status != "reversed",
            )
            .order_by(FuelTransaction.transaction_time.desc(), FuelTransaction.id.desc())
            .limit(12)
            .all()
        )

        if len(recent_txs) >= 5:
            same_station_count = sum(1 for item in recent_txs[:10] if item.station_id == tx.station_id)
            if same_station_count >= 8:
                alerts.append(
                    _rule(
                        RULE_SUSPICIOUS_STATION_CONCENTRATION,
                        SEVERITY_MEDIUM,
                        "Vehicle shows suspicious concentration at a single station",
                    )
                )

        borderline_count = 0
        lower_bound = vehicle.tank_capacity_liters * 0.95
        upper_bound = vehicle.tank_capacity_liters * 1.1
        for item in recent_txs:
            if lower_bound <= item.liters <= upper_bound:
                borderline_count += 1
        if borderline_count >= 3:
            alerts.append(
                _rule(
                    RULE_REPEATED_BORDERLINE_OVER_LIMIT,
                    SEVERITY_HIGH,
                    "Repeated borderline over-limit fueling behavior detected",
                )
            )

        if len(recent_txs) >= 4:
            ordered = sorted(recent_txs, key=lambda item: item.transaction_time)
            ratios: list[float] = []
            for prev, cur in zip(ordered[:-1], ordered[1:]):
                odometer_delta = cur.odometer - prev.odometer
                if odometer_delta > 0:
                    ratios.append(cur.liters / odometer_delta)
            if len(ratios) >= 3:
                latest_ratio = ratios[-1]
                historical_avg = sum(ratios[:-1]) / max(1, len(ratios[:-1]))
                if historical_avg > 0 and latest_ratio > historical_avg * 2:
                    alerts.append(
                        _rule(
                            RULE_UNUSUAL_CONSUMPTION_TREND,
                            SEVERITY_MEDIUM,
                            "Unusual fuel consumption trend detected",
                        )
                    )

        if len(recent_txs) >= 2:
            ordered = sorted(recent_txs, key=lambda item: item.transaction_time)
            prev = ordered[-2]
            cur = ordered[-1]
            time_hours = (cur.transaction_time - prev.transaction_time).total_seconds() / 3600
            odometer_delta = cur.odometer - prev.odometer
            if time_hours > 0 and odometer_delta > 1500 and time_hours <= 1:
                alerts.append(
                    _rule(
                        RULE_IMPOSSIBLE_ODOMETER_PROGRESSION,
                        SEVERITY_CRITICAL,
                        "Impossible odometer progression detected for short time interval",
                    )
                )

        if alerts:
            create_alerts_for_transaction(
                db,
                transaction=tx,
                alerts=alerts,
                actor_user_id=actor_user_id or tx.created_by_user_id,
                request_id=request_id,
            )
            db.commit()
    finally:
        db.close()


def list_alerts(db: Session) -> list[FraudAlert]:
    return db.query(FraudAlert).order_by(FraudAlert.id.desc()).all()


def get_alert_or_404(db: Session, alert_id: int) -> FraudAlert:
    alert = db.query(FraudAlert).filter(FraudAlert.id == alert_id).first()
    if not alert:
        raise ValueError("Fraud alert not found")
    return alert


def resolve_alert(db: Session, alert: FraudAlert, reviewer_id: int, note: str | None, request_id: str | None) -> FraudAlert:
    before = {
        "status": alert.status,
        "reviewed_by_user_id": alert.reviewed_by_user_id,
        "reviewed_at": str(alert.reviewed_at) if alert.reviewed_at else None,
    }
    alert.status = "confirmed"
    alert.reviewed_by_user_id = reviewer_id
    alert.reviewed_at = datetime.utcnow()
    if note:
        alert.message = f"{alert.message} | review_note={note}"

    write_audit_log(
        db,
        actor_user_id=reviewer_id,
        entity_type="fraud_alert",
        entity_id=alert.id,
        action="resolve",
        before=before,
        after={
            "status": alert.status,
            "reviewed_by_user_id": alert.reviewed_by_user_id,
            "reviewed_at": str(alert.reviewed_at),
        },
        request_id=request_id,
    )

    db.commit()
    db.refresh(alert)
    return alert


def dismiss_alert(db: Session, alert: FraudAlert, reviewer_id: int, note: str | None, request_id: str | None) -> FraudAlert:
    before = {
        "status": alert.status,
        "reviewed_by_user_id": alert.reviewed_by_user_id,
        "reviewed_at": str(alert.reviewed_at) if alert.reviewed_at else None,
    }
    alert.status = "dismissed"
    alert.reviewed_by_user_id = reviewer_id
    alert.reviewed_at = datetime.utcnow()
    if note:
        alert.message = f"{alert.message} | dismiss_note={note}"

    write_audit_log(
        db,
        actor_user_id=reviewer_id,
        entity_type="fraud_alert",
        entity_id=alert.id,
        action="dismiss",
        before=before,
        after={
            "status": alert.status,
            "reviewed_by_user_id": alert.reviewed_by_user_id,
            "reviewed_at": str(alert.reviewed_at),
        },
        request_id=request_id,
    )

    db.commit()
    db.refresh(alert)
    return alert
