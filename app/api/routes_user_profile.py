# app/api/routes_user_profile.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import FirebaseUser, get_current_user, get_db
from app.schemas.user_profile import UserProfileRead, UserProfileUpdate
from app.services.user_profile_service import UserProfileService


router = APIRouter(
    prefix="/user-profile",
    tags=["user-profile"],
)

profile_service = UserProfileService()


@router.get("/me", response_model=UserProfileRead)
def get_me(
    db: Session = Depends(get_db),
    current_user: FirebaseUser = Depends(get_current_user),
):
    return profile_service.get_or_create_me(
        db=db,
        firebase_uid=current_user.uid,
        firebase_email=current_user.email,
        firebase_name=current_user.name,
        firebase_phone=getattr(current_user, "phone_number", None),
    )


@router.put("/me", response_model=UserProfileRead)
def update_me(
    payload: UserProfileUpdate,
    db: Session = Depends(get_db),
    current_user: FirebaseUser = Depends(get_current_user),
):
    return profile_service.update_me(
        db=db,
        firebase_uid=current_user.uid,
        data=payload,
    )