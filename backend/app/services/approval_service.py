import json
import logging
import uuid
from dataclasses import dataclass
from datetime import datetime

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.fuel_policy import FuelPolicy
from app.models.fuel_transaction import FuelTransaction
from app.models.station import FuelStation
from app.models.user import User
from app.models.vehicle import Vehicle
from app.services.audit import write_audit_log
import app.services.fraud_service as fraud_service_module

logger = logging.getLogger(__name__)

DECISION_APPROVED = "APPROVED"
DECISION_REJECTED = "REJECTED"
DECISION_REVERSED = "REVERSED"

RC_POLICY_MATCHED = "POLICY_MATCHED"
RC_NO_POLICY_APPLIED = "NO_POLICY_APPLIED"
RC_VEHICLE_NOT_ACTIVE = "VEHICLE_NOT_ACTIVE"
RC_STATION_NOT_ACTIVE = "STATION_NOT_ACTIVE"
RC_TANK_CAPACITY_EXCEEDED = "TANK_CAPACITY_EXCEEDED"
RC_POLICY_MAX_LITERS_EXCEEDED = "POLICY_MAX_LITERS_EXCEEDED"
RC_POLICY_MAX_AMOUNT_EXCEEDED = "POLICY_MAX_AMOUNT_EXCEEDED"
RC_POLICY_DAILY_TXN_LIMIT_EXCEEDED = "POLICY_DAILY_TXN_LIMIT_EXCEEDED"
RC_POLICY_TIME_WINDOW_VIOLATION = "POLICY_TIME_WINDOW_VIOLATION"
RC_POLICY_REGION_VIOLATION = "POLICY_REGION_VIOLATION"
RC_ODOMETER_REGRESSION = "ODOMETER_REGRESSION"
RC_TRANSACTION_NOT_FOUND = "TRANSACTION_NOT_FOUND"
RC_ALREADY_REVERSED = "ALREADY_REVERSED"


@dataclass
class ApprovalDecision:
    approved: bool
    decision_code: str
    reason_codes: list[str]
    calculated_total_amount: float
    fraud_flags: list[str]
    matched_policy_id: int | None


def _publish_internal_event(event_name: str, payload: dict) -> None:
    event_record = {"event_name": event_name, "payload": payload}
    print(f"internal_event={json.dumps(event_record, default=str)}")
    logger.info("internal_event=%s payload=%s", event_name, json.dumps(payload, default=str))


def _policy_match_score(policy: FuelPolicy) -> int:
    score = 0
    if policy.vehicle_id is not None:
        score += 2
    if policy.agency_name is not None:
        score += 1
    return score


def _load_matching_policy(db: Session, vehicle: Vehicle) -> FuelPolicy | None:
    policies = (
        db.query(FuelPolicy)
        .filter(FuelPolicy.is_active.is_(True))
        .filter((FuelPolicy.vehicle_id.is_(None)) | (FuelPolicy.vehicle_id == vehicle.id))
        .filter((FuelPolicy.agency_name.is_(None)) | (FuelPolicy.agency_name == vehicle.agency_name))
        .all()
    )

    if not policies:
        return None

    policies.sort(key=lambda policy: (_policy_match_score(policy), policy.id), reverse=True)
    return policies[0]


def _in_allowed_hours(tx_time: datetime, start_hour: int | None, end_hour: int | None) -> bool:
    if start_hour is None or end_hour is None:
        return True
    hour = tx_time.hour
    if start_hour <= end_hour:
        return start_hour <= hour <= end_hour
    return hour >= start_hour or hour <= end_hour


def _parse_regions(value: str | None) -> list[str]:
    if not value:
        return []
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError:
        return []
    if not isinstance(parsed, list):
        return []
    return [str(item).strip().lower() for item in parsed if str(item).strip()]


def _latest_vehicle_tx(db: Session, vehicle_id: int) -> FuelTransaction | None:
    return (
        db.query(FuelTransaction)
        .filter(FuelTransaction.vehicle_id == vehicle_id, FuelTransaction.deleted_at.is_(None))
        .order_by(FuelTransaction.transaction_time.desc(), FuelTransaction.id.desc())
        .first()
    )


def evaluate_request(
    db: Session,
    *,
    actor: User,
    payload: dict,
    request_id: str | None,
    action: str,
) -> ApprovalDecision:
    vehicle = db.query(Vehicle).filter(Vehicle.id == payload["vehicle_id"], Vehicle.deleted_at.is_(None)).first()
    station = db.query(FuelStation).filter(FuelStation.id == payload["station_id"], FuelStation.deleted_at.is_(None)).first()

    reason_codes: list[str] = []
    fraud_flags: list[str] = []

    calculated_total_amount = payload["liters"] * payload["price_per_liter"]

    if not vehicle or vehicle.status != "active":
        reason_codes.append(RC_VEHICLE_NOT_ACTIVE)
    if not station or not station.is_active:
        reason_codes.append(RC_STATION_NOT_ACTIVE)

    if vehicle and payload["liters"] > vehicle.tank_capacity_liters * 1.1:
        reason_codes.append(RC_TANK_CAPACITY_EXCEEDED)

    policy = _load_matching_policy(db, vehicle) if vehicle else None
    if policy:
        reason_codes.append(RC_POLICY_MATCHED)

        if payload["liters"] > policy.max_liters_per_txn:
            reason_codes.append(RC_POLICY_MAX_LITERS_EXCEEDED)

        if calculated_total_amount > policy.max_amount_per_txn:
            reason_codes.append(RC_POLICY_MAX_AMOUNT_EXCEEDED)

        day_start = payload["transaction_time"].replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = payload["transaction_time"].replace(hour=23, minute=59, second=59, microsecond=999999)
        day_count = (
            db.query(FuelTransaction)
            .filter(
                FuelTransaction.vehicle_id == payload["vehicle_id"],
                FuelTransaction.deleted_at.is_(None),
                FuelTransaction.status != "reversed",
                FuelTransaction.transaction_time >= day_start,
                FuelTransaction.transaction_time <= day_end,
            )
            .count()
        )
        if day_count >= policy.max_txns_per_day:
            reason_codes.append(RC_POLICY_DAILY_TXN_LIMIT_EXCEEDED)

        if not _in_allowed_hours(payload["transaction_time"], policy.allowed_start_hour, policy.allowed_end_hour):
            reason_codes.append(RC_POLICY_TIME_WINDOW_VIOLATION)

        allowed_regions = _parse_regions(policy.allowed_regions_json)
        if allowed_regions and station and station.region.lower() not in allowed_regions:
            reason_codes.append(RC_POLICY_REGION_VIOLATION)
    else:
        reason_codes.append(RC_NO_POLICY_APPLIED)

    previous_tx = _latest_vehicle_tx(db, payload["vehicle_id"])
    if previous_tx and payload["odometer"] < previous_tx.odometer:
        fraud_flags.append(RC_ODOMETER_REGRESSION)

    fraud_alert_candidates, fraud_rule_codes = fraud_service_module.evaluate_synchronous(
        db,
        vehicle_id=payload["vehicle_id"],
        station_id=payload["station_id"],
        liters=payload["liters"],
        price_per_liter=payload["price_per_liter"],
        odometer=payload["odometer"],
        transaction_time=payload["transaction_time"],
    )
    if fraud_alert_candidates:
        fraud_flags.extend(fraud_rule_codes)
    fraud_flags = sorted(set(fraud_flags))

    rejection_codes = {
        RC_VEHICLE_NOT_ACTIVE,
        RC_STATION_NOT_ACTIVE,
        RC_TANK_CAPACITY_EXCEEDED,
        RC_POLICY_MAX_LITERS_EXCEEDED,
        RC_POLICY_MAX_AMOUNT_EXCEEDED,
        RC_POLICY_DAILY_TXN_LIMIT_EXCEEDED,
        RC_POLICY_TIME_WINDOW_VIOLATION,
        RC_POLICY_REGION_VIOLATION,
    }

    approved = not any(code in rejection_codes for code in reason_codes)
    decision_code = DECISION_APPROVED if approved else DECISION_REJECTED

    decision = ApprovalDecision(
        approved=approved,
        decision_code=decision_code,
        reason_codes=reason_codes,
        calculated_total_amount=calculated_total_amount,
        fraud_flags=fraud_flags,
        matched_policy_id=policy.id if policy else None,
    )

    write_audit_log(
        db,
        actor_user_id=actor.id,
        entity_type="approval_decision",
        entity_id=payload.get("vehicle_id", 0),
        action=action,
        before=payload,
        after={
            "approved": decision.approved,
            "decision_code": decision.decision_code,
            "reason_codes": decision.reason_codes,
            "fraud_flags": decision.fraud_flags,
            "calculated_total_amount": decision.calculated_total_amount,
            "matched_policy_id": decision.matched_policy_id,
        },
        request_id=request_id,
    )

    _publish_internal_event(
        "approval.decision",
        {
            "actor_user_id": actor.id,
            "approved": decision.approved,
            "decision_code": decision.decision_code,
            "reason_codes": decision.reason_codes,
            "vehicle_id": payload.get("vehicle_id"),
            "station_id": payload.get("station_id"),
            "matched_policy_id": decision.matched_policy_id,
            "request_id": request_id,
        },
    )

    return decision


def submit_approval(db: Session, *, actor: User, payload: dict, request_id: str | None) -> tuple[ApprovalDecision, int | None]:
    decision = evaluate_request(db, actor=actor, payload=payload, request_id=request_id, action="submit")
    if not decision.approved:
        db.commit()
        return decision, None

    tx = FuelTransaction(
        transaction_uid=f"TX-{uuid.uuid4().hex[:12].upper()}",
        vehicle_id=payload["vehicle_id"],
        station_id=payload["station_id"],
        user_id=actor.id,
        liters=payload["liters"],
        price_per_liter=payload["price_per_liter"],
        total_amount=decision.calculated_total_amount,
        odometer=payload["odometer"],
        transaction_time=payload["transaction_time"],
        gps_lat=payload["gps_lat"],
        gps_lon=payload["gps_lon"],
        receipt_number=payload.get("receipt_number"),
        receipt_image_url=None,
        status="approved",
        rejection_reason=None,
        fraud_flags_json=json.dumps(decision.fraud_flags) if decision.fraud_flags else None,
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
        action="approval_submit_create",
        before=None,
        after={
            "transaction_id": tx.id,
            "transaction_uid": tx.transaction_uid,
            "decision_code": decision.decision_code,
            "reason_codes": decision.reason_codes,
        },
        request_id=request_id,
    )

    _publish_internal_event(
        "approval.submitted",
        {
            "actor_user_id": actor.id,
            "transaction_id": tx.id,
            "approved": True,
            "reason_codes": decision.reason_codes,
            "request_id": request_id,
        },
    )

    db.commit()
    return decision, tx.id


def reverse_transaction(
    db: Session,
    *,
    actor: User,
    transaction_id: int,
    reason: str | None,
    request_id: str | None,
) -> tuple[ApprovalDecision, int | None]:
    tx = db.query(FuelTransaction).filter(FuelTransaction.id == transaction_id).first()
    if not tx:
        decision = ApprovalDecision(
            approved=False,
            decision_code=DECISION_REJECTED,
            reason_codes=[RC_TRANSACTION_NOT_FOUND],
            calculated_total_amount=0,
            fraud_flags=[],
            matched_policy_id=None,
        )
        write_audit_log(
            db,
            actor_user_id=actor.id,
            entity_type="approval_decision",
            entity_id=transaction_id,
            action="reverse",
            before={"transaction_id": transaction_id},
            after={"decision_code": decision.decision_code, "reason_codes": decision.reason_codes},
            request_id=request_id,
        )
        db.commit()
        return decision, None

    if tx.status == "reversed" or tx.deleted_at is not None:
        decision = ApprovalDecision(
            approved=False,
            decision_code=DECISION_REJECTED,
            reason_codes=[RC_ALREADY_REVERSED],
            calculated_total_amount=tx.total_amount,
            fraud_flags=[],
            matched_policy_id=None,
        )
        write_audit_log(
            db,
            actor_user_id=actor.id,
            entity_type="approval_decision",
            entity_id=tx.id,
            action="reverse",
            before={"status": tx.status, "deleted_at": str(tx.deleted_at) if tx.deleted_at else None},
            after={"decision_code": decision.decision_code, "reason_codes": decision.reason_codes},
            request_id=request_id,
        )
        db.commit()
        return decision, tx.id

    before = {
        "status": tx.status,
        "deleted_at": str(tx.deleted_at) if tx.deleted_at else None,
        "rejection_reason": tx.rejection_reason,
    }
    tx.status = "reversed"
    tx.deleted_at = datetime.utcnow()
    tx.updated_at = datetime.utcnow()
    tx.rejection_reason = reason

    decision = ApprovalDecision(
        approved=False,
        decision_code=DECISION_REVERSED,
        reason_codes=[DECISION_REVERSED],
        calculated_total_amount=tx.total_amount,
        fraud_flags=[],
        matched_policy_id=None,
    )

    write_audit_log(
        db,
        actor_user_id=actor.id,
        entity_type="fuel_transaction",
        entity_id=tx.id,
        action="reverse",
        before=before,
        after={
            "status": tx.status,
            "deleted_at": str(tx.deleted_at),
            "rejection_reason": tx.rejection_reason,
            "decision_code": decision.decision_code,
        },
        request_id=request_id,
    )

    _publish_internal_event(
        "approval.reversed",
        {
            "actor_user_id": actor.id,
            "transaction_id": tx.id,
            "reason": reason,
            "request_id": request_id,
        },
    )

    db.commit()
    return decision, tx.id
