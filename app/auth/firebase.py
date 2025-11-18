# app/auth/firebase.py
import firebase_admin
from firebase_admin import credentials, auth
from functools import lru_cache

from fastapi import HTTPException, status
from app.core.config import get_settings


@lru_cache
def _init_firebase_app():
    settings = get_settings()
    cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS)
    return firebase_admin.initialize_app(cred)


def verify_firebase_token(id_token: str) -> dict:
    """
    Verifies Firebase ID token and returns the decoded payload.
    Raises HTTPException(401) on failure.
    """
    _init_firebase_app()
    try:
        decoded = auth.verify_id_token(id_token)
        return decoded
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired Firebase token",
        ) from exc