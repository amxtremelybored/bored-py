from typing import Optional

from sqlalchemy.orm import Session

from app.models.user_profile import UserProfile
from app.schemas.user_profile import UserProfileRead, UserProfileUpdate


class UserProfileService:
    def _to_read_schema(self, profile: UserProfile) -> UserProfileRead:
        is_complete = bool(profile.display_name and profile.age is not None)

        return UserProfileRead(
            id=str(profile.id),
            uid=profile.uid,
            display_name=profile.display_name,
            age=profile.age,
            phone=profile.phone,
            email=profile.email,
            status=profile.status,
            created_at=profile.created_at,
            updated_at=profile.updated_at,
            is_complete=is_complete,
        )

    def get_or_create_me(
        self,
        db: Session,
        firebase_uid: str,
        firebase_email: Optional[str],
        firebase_name: Optional[str],
        firebase_phone: Optional[str] = None,
    ) -> UserProfileRead:
        profile = (
            db.query(UserProfile)
            .filter(UserProfile.uid == firebase_uid)
            .first()
        )

        if profile is None:
            profile = UserProfile(
                uid=firebase_uid,
                email=firebase_email,
                display_name=firebase_name,
                phone=firebase_phone,
                status="ACTIVE",
            )
            db.add(profile)
            db.commit()
            db.refresh(profile)

        return self._to_read_schema(profile)

    def update_me(
        self,
        db: Session,
        firebase_uid: str,
        data: UserProfileUpdate,
    ) -> UserProfileRead:
        profile = (
            db.query(UserProfile)
            .filter(UserProfile.uid == firebase_uid)
            .first()
        )

        update_data = data.model_dump(exclude_unset=True)

        if profile is None:
            profile = UserProfile(
                uid=firebase_uid,
                status="ACTIVE",
                **update_data,
            )
            db.add(profile)
        else:
            for field, value in update_data.items():
                setattr(profile, field, value)

        db.commit()
        db.refresh(profile)

        return self._to_read_schema(profile)