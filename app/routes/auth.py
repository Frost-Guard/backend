from fastapi import APIRouter, Depends, Header, HTTPException
from app.db import supabase, supabase_auth
from app.schemas.schema import (
    AuthResponse,
    LoginRequest,
    ProfileUpdateRequest,
    RegisterRequest,
)

router = APIRouter(prefix="/auth", tags=["auth"])


def get_current_user(authorization: str = Header(default="")):
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing Bearer token")
    token = authorization.removeprefix("Bearer ").strip()
    try:
        res = supabase.auth.get_user(token)
        if not res.user:
            raise HTTPException(status_code=401, detail="Invalid token")
        return res.user
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")


@router.post("/register", response_model=AuthResponse)
def register(data: RegisterRequest):
    try:
        res = supabase_auth.auth.sign_up(
            {
                "email": data.email,
                "password": data.password,
                "options": {"data": {"name": data.name}},
            }
        )
        if not res.user:
            raise HTTPException(status_code=400, detail="Could not create user")

        return AuthResponse(
            user_id=res.user.id,
            email=res.user.email,
            name=data.name,
            access_token=res.session.access_token if res.session else None,
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/login", response_model=AuthResponse)
def login(data: LoginRequest):
    try:
        res = supabase_auth.auth.sign_in_with_password(
            {
                "email": data.email,
                "password": data.password,
            }
        )
        if not res.user or not res.session:
            raise HTTPException(status_code=401, detail="Invalid email or password")
        return AuthResponse(
            user_id=res.user.id,
            email=res.user.email,
            access_token=res.session.access_token,
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))

@router.get("/me")
def get_me(user=Depends(get_current_user)):
    res = (
        supabase.table("profiles")
        .select("*")
        .eq("id", user.id)
        .single()
        .execute()
    )
    data = res.data
    if isinstance(data, list):
        profile = data[0] if data else None
    elif isinstance(data, dict):
        profile = data or None
    else:
        profile = None
    return {"user_id": user.id, "email": user.email, "profile": profile}


@router.patch("/me")
def update_me(data: ProfileUpdateRequest, user=Depends(get_current_user)):
    updates = data.model_dump(exclude_none=True)
    if not updates:
        raise HTTPException(status_code=400, detail="No fields to update")

    res = (
        supabase.table("profiles")
        .update(updates)
        .eq("id", user.id)
        .execute()
    )
    if not res.data:
        raise HTTPException(status_code=404, detail="Profile not found")
    return res.data[0]