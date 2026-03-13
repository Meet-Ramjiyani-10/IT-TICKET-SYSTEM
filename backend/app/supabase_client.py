from __future__ import annotations

from fastapi import HTTPException
from supabase import Client, create_client

from .config import settings


def _build_client(key: str | None) -> Client:
    if not settings.supabase_url or not key:
        raise HTTPException(
            status_code=500,
            detail="Supabase is not configured. Set SUPABASE_URL and key env vars.",
        )
    return create_client(settings.supabase_url, key)


def get_anon_client() -> Client:
    return _build_client(settings.supabase_anon_key)


def get_service_client() -> Client:
    return _build_client(settings.supabase_service_role_key)
