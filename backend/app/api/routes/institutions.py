from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin, get_current_user
from app.db.session import get_db
from app.models.institution import Institution
from app.models.user import User
from app.schemas.institution import InstitutionCreate, InstitutionOut, InstitutionUpdate

router = APIRouter(prefix="/institutions", tags=["instituciones"])


@router.get("", response_model=list[InstitutionOut])
def list_institutions(
    only_active: bool = Query(True),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[Institution]:
    query = db.query(Institution)
    if only_active:
        query = query.filter(Institution.is_active.is_(True))
    return query.order_by(Institution.name.asc()).all()


@router.get("/{institution_id}", response_model=InstitutionOut)
def get_institution(institution_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)) -> Institution:
    item = db.query(Institution).filter(Institution.id == institution_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Institucion no encontrada")
    return item


@router.post("", response_model=InstitutionOut)
def create_institution(
    payload: InstitutionCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
) -> Institution:
    if db.query(Institution).filter((Institution.code == payload.code) | (Institution.name == payload.name)).first():
        raise HTTPException(status_code=400, detail="Ya existe una institucion con ese codigo o nombre")

    item = Institution(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.put("/{institution_id}", response_model=InstitutionOut)
def update_institution(
    institution_id: int,
    payload: InstitutionUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
) -> Institution:
    item = db.query(Institution).filter(Institution.id == institution_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Institucion no encontrada")

    data = payload.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(item, key, value)

    db.commit()
    db.refresh(item)
    return item
