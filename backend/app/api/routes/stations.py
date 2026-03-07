import uuid

from fastapi import APIRouter, Depends, Query, Request, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin, get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.station import FuelStationCreate, FuelStationOut, FuelStationUpdate
from app.services import station_service

router = APIRouter(prefix="/stations", tags=["fuel stations"])


def _request_id(request: Request) -> str:
    return request.headers.get("x-request-id") or str(uuid.uuid4())


@router.get("", response_model=list[FuelStationOut])
def list_stations(
    include_deleted: bool = Query(False),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    effective_include = include_deleted and current_user.is_admin
    return station_service.list_stations(db, include_deleted=effective_include)


@router.get("/{station_id}", response_model=FuelStationOut)
def get_station(
    station_id: int,
    include_deleted: bool = Query(False),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    effective_include = include_deleted and current_user.is_admin
    return station_service.get_station_or_404(db, station_id, include_deleted=effective_include)


@router.post("", response_model=FuelStationOut, status_code=status.HTTP_201_CREATED)
def create_station(
    payload: FuelStationCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    return station_service.create_station(db, payload, current_admin, _request_id(request))


@router.put("/{station_id}", response_model=FuelStationOut)
def update_station(
    station_id: int,
    payload: FuelStationUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    station = station_service.get_station_or_404(db, station_id, include_deleted=True)
    return station_service.update_station(db, station, payload, current_admin, _request_id(request))


@router.delete("/{station_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
def delete_station(
    station_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
) -> Response:
    station = station_service.get_station_or_404(db, station_id, include_deleted=True)
    station_service.soft_delete_station(db, station, current_admin, _request_id(request))
    return Response(status_code=status.HTTP_204_NO_CONTENT)
