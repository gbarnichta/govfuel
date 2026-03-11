from fastapi import APIRouter, Depends, HTTPException, Query

from app.api.deps import get_current_admin
from app.models.user import User
from app.services.identity_service import build_login_url, list_provider_metadata

router = APIRouter(prefix="/auth/sso", tags=["identidad"])


@router.get("/providers")
def get_sso_providers() -> dict:
    return {"proveedores": list_provider_metadata()}


@router.get("/login-url")
def get_sso_login_url(
    provider: str = Query(...),
    redirect_uri: str = Query(...),
    _: User = Depends(get_current_admin),
) -> dict:
    try:
        url = build_login_url(provider, redirect_uri)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {
        "provider": provider,
        "login_url": url,
    }
