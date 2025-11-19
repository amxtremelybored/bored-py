# app/repositories/user_preference_repository.py
from typing import List
from sqlalchemy.orm import Session

from app.models.user_preference import UserPreference
from app.models.topic import Topic


class UserPreferenceRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_topic_preferences(self, user_profile_id) -> List[Topic]:
        """
        Return the Topic rows that this user_profile_id has selected.
        """
        return (
            self.db.query(Topic)
            .join(UserPreference, UserPreference.topic_id == Topic.id)
            .filter(UserPreference.user_profile_id == user_profile_id)
            .order_by(UserPreference.created_at.asc())
            .all()
        )

    def set_topic_preferences(
        self,
        user_profile_id,
        topic_ids: List[int],
    ) -> List[Topic]:
        """
        Replace all topic preferences for a user with the given topic_ids.
        """
        # Delete existing prefs
        (
            self.db.query(UserPreference)
            .filter(UserPreference.user_profile_id == user_profile_id)
            .delete(synchronize_session=False)
        )

        # Insert new prefs
        for tid in topic_ids:
            pref = UserPreference(
                user_profile_id=user_profile_id,
                topic_id=tid,
            )
            self.db.add(pref)

        self.db.commit()

        # Return the Topic objects for convenience
        return (
            self.db.query(Topic)
            .filter(Topic.id.in_(topic_ids))
            .all()
        )