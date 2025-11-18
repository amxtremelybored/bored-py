# app/api/deps.py
from typing import Generator, Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel
from sqlalchemy.orm import Session

import firebase_admin
from firebase_admin import auth, credentials

from app.core.config import settings
from app.core.db import SessionLocal


# ---------- DB dependency ----------

def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ---------- Firebase init ----------

# Raw private key from .env
private_key_raw = settings.FIREBASE_PRIVATE_KEY.strip()

# If it has \n escapes, convert to real newlines
if "\\n" in private_key_raw:
    private_key = private_key_raw.replace("\\n", "\n")
else:
    private_key = private_key_raw

firebase_cred = credentials.Certificate(
    {
        "type": "service_account",
        "project_id": settings.FIREBASE_PROJECT_ID,
        "client_email": settings.FIREBASE_CLIENT_EMAIL,
        "private_key": private_key,
        "token_uri": "https://oauth2.googleapis.com/token",
    }
)

try:
    firebase_app = firebase_admin.get_app()
except ValueError:
    firebase_app = firebase_admin.initialize_app(firebase_cred)


# ---------- Current user model + dependency ----------

class FirebaseUser(BaseModel):
    uid: str
    email: Optional[str] = None
    name: Optional[str] = None


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    creds: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> FirebaseUser:
    if creds is None or creds.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid Authorization header",
        )

    token = creds.credentials

    try:
        decoded = auth.verify_id_token(token, app=firebase_app)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired Firebase ID token",
        )

    uid: str = decoded.get("uid")
    email: Optional[str] = decoded.get("email")
    name: Optional[str] = decoded.get("name") or decoded.get("display_name")

    if not uid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Firebase token: no uid",
        )

    return FirebaseUser(uid=uid, email=email, name=name)