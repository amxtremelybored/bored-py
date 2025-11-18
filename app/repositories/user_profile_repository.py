from typing import Optional
from sqlalchemy.orm import Session

from app.models.user_profile import UserProfile
from app.schemas.user_profile import UserProfileCreate, UserProfileUpdate


class UserProfileRepository:
    @staticmethod
    def get_by_uid(db: Session, uid: str) -> Optional[UserProfile]:
        return (
            db.query(UserProfile)
            .filter(UserProfile.uid == uid)
            .first()
        )

    @staticmethod
    def create_for_uid(
        db: Session,
        uid: str,
        data: UserProfileCreate,
    ) -> UserProfile:
        obj = UserProfile(
            uid=uid,
            display_name=data.display_name,
            age=data.age,
            phone=data.phone,
            email=data.email,
            status=data.status or "ACTIVE",
        )
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj

    @staticmethod
    def update(
        db: Session,
        obj: UserProfile,
        data: UserProfileUpdate,
    ) -> UserProfile:
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(obj, field, value)
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj