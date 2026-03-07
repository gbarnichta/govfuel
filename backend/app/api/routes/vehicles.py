import uuid

from fastapi import APIRouter, Depends, Query, Request, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin, get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.vehicle import VehicleCreate, VehicleOut, VehicleUpdate
from app.services import vehicle_service

router = APIRouter(prefix="/vehicles", tags=["vehicles"])


def _request_id(request: Request) -> str:
    return request.headers.get("x-request-id") or str(uuid.uuid4())


@router.get("", response_model=list[VehicleOut])
def list_vehicles(
    include_deleted: bool = Query(False),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list:
    effective_include = include_deleted and current_user.is_admin
    return vehicle_service.list_vehicles(db, include_deleted=effective_include)


@router.get("/{vehicle_id}", response_model=VehicleOut)
def get_vehicle(
    vehicle_id: int,
    include_deleted: bool = Query(False),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    effective_include = include_deleted and current_user.is_admin
    return vehicle_service.get_vehicle_or_404(db, vehicle_id, include_deleted=effective_include)


@router.post("", response_model=VehicleOut, status_code=status.HTTP_201_CREATED)
def create_vehicle(
    payload: VehicleCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    return vehicle_service.create_vehicle(db, payload, current_admin, _request_id(request))


@router.put("/{vehicle_id}", response_model=VehicleOut)
def update_vehicle(
    vehicle_id: int,
    payload: VehicleUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    vehicle = vehicle_service.get_vehicle_or_404(db, vehicle_id, include_deleted=True)
    return vehicle_service.update_vehicle(db, vehicle, payload, current_admin, _request_id(request))


@router.delete("/{vehicle_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
def delete_vehicle(
    vehicle_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
) -> Response:
    vehicle = vehicle_service.get_vehicle_or_404(db, vehicle_id, include_deleted=True)
    vehicle_service.soft_delete_vehicle(db, vehicle, current_admin, _request_id(request))
    return Response(status_code=status.HTTP_204_NO_CONTENT)
