from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin, get_current_user, get_current_user_optional
from app.core.security import get_password_hash
from app.db.session import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserOut

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserOut)
def read_me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.get("", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db), _: User = Depends(get_current_admin)) -> list[User]:
    return db.query(User).order_by(User.id.desc()).all()


@router.post("", response_model=UserOut)
def create_user(
    payload: UserCreate,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_current_user_optional),
) -> User:
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="El correo ya esta en uso")

    user_count = db.query(User).count()
    if user_count > 0:
        if current_user is None or not current_user.is_admin:
            raise HTTPException(status_code=403, detail="Se requieren privilegios de administrador")
    else:
        payload.is_admin = True

    user = User(
        email=payload.email,
        full_name=payload.full_name,
        hashed_password=get_password_hash(payload.password),
        institution_id=payload.institution_id,
        is_admin=payload.is_admin,
        is_fraud_reviewer=payload.is_fraud_reviewer,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
