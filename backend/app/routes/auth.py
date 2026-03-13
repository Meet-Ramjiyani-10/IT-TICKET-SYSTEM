from __future__ import annotations

from fastapi import APIRouter, Header, HTTPException

from app.schemas import LoginRequest, LoginResponse, UserDTO
from app.supabase_client import get_anon_client

router = APIRouter(prefix="/api/auth", tags=["auth"])


def _extract_token(authorization: str | None) -> str:
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing Authorization header")
    parts = authorization.split(" ", 1)
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise HTTPException(status_code=401, detail="Invalid Authorization header format")
    return parts[1].strip()


@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest) -> LoginResponse:
    supabase = get_anon_client()
    try:
        auth_response = supabase.auth.sign_in_with_password(
            {
                "email": payload.email,
                "password": payload.password,
            }
        )
        session = getattr(auth_response, "session", None)
        user = getattr(auth_response, "user", None)
        token = getattr(session, "access_token", None)

        if not token or not user:
            raise HTTPException(status_code=401, detail="Invalid email or password")

        name = (getattr(user, "user_metadata", {}) or {}).get("name") or payload.email.split("@")[0]

        return LoginResponse(
            token=token,
            user=UserDTO(
                id=str(getattr(user, "id", "")),
                email=getattr(user, "email", None),
                name=name,
            ),
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=401, detail="Invalid email or password") from exc


@router.post("/logout")
def logout() -> dict[str, bool]:
    return {"success": True}


@router.get("/me", response_model=UserDTO)
def me(authorization: str | None = Header(default=None)) -> UserDTO:
    token = _extract_token(authorization)
    supabase = get_anon_client()

    try:
        user_response = supabase.auth.get_user(token)
        user = getattr(user_response, "user", None)
        if not user:
            raise HTTPException(status_code=401, detail="Invalid token")

        metadata = getattr(user, "user_metadata", {}) or {}
        return UserDTO(
            id=str(getattr(user, "id", "")),
            email=getattr(user, "email", None),
            name=metadata.get("name") or (getattr(user, "email", "user").split("@")[0]),
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=401, detail="Invalid token") from exc
