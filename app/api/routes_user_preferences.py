# app/api/routes_user_preferences.py
from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.repositories.user_preference_repository import UserPreferenceRepository
from app.repositories.user_profile_repository import UserProfileRepository
from app.schemas.user_preference import (
    UserPreferenceCreate,
    UserPreferenceMeResponse,
    TopicPreferenceItem,
)

router = APIRouter(prefix="/user-preferences", tags=["user-preferences"])


@router.get("/me", response_model=UserPreferenceMeResponse)
def get_my_preferences(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),  # Firebase user (has .uid)
):
    """
    Return the current user's topic preferences.

    - Uses Firebase UID to look up UserProfile (DB).
    - If profile doesn't exist yet, return an empty list.
    """
    # 🔹 UserProfileRepository uses only @staticmethods → DON'T instantiate
    profile = UserProfileRepository.get_by_uid(db, current_user.uid)

    if profile is None:
        # User logged in but hasn't created/saved a profile yet → no prefs
        return UserPreferenceMeResponse(preferences=[])

    pref_repo = UserPreferenceRepository(db)
    topics = pref_repo.get_topic_preferences(profile.id)

    items = [
        TopicPreferenceItem(
            id=t.id,
            name=t.name,
            emoji=(t.emoji or "🤔"),
        )
        for t in topics
    ]

    return UserPreferenceMeResponse(preferences=items)


@router.put("/me", response_model=UserPreferenceMeResponse)
def set_my_preferences(
    payload: UserPreferenceCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),  # Firebase user (has .uid)
):
    """
    Replace the current user's topic preferences.

    - Enforce max 3 topics here (and/or inside repository).
    - Requires an existing UserProfile.
    """
    profile = UserProfileRepository.get_by_uid(db, current_user.uid)

    if profile is None:
        raise HTTPException(
            status_code=400,
            detail="User profile not found; please complete your profile first.",
        )

    if len(payload.topic_ids) > 3:
        raise HTTPException(
            status_code=400,
            detail="You can select up to 3 topics only.",
        )

    pref_repo = UserPreferenceRepository(db)

    # This method exists in your repo: set_topic_preferences(...)
    topics = pref_repo.set_topic_preferences(
        user_profile_id=profile.id,
        topic_ids=payload.topic_ids,
    )

    items = [
        TopicPreferenceItem(
            id=t.id,
            name=t.name,
            emoji=(t.emoji or "🤔"),
        )
        for t in topics
    ]

    return UserPreferenceMeResponse(preferences=items)