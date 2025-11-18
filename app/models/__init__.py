# app/models/__init__.py

from app.models.user_profile import UserProfile  # if you have it
from app.models.topic import Topic, TopicContent

__all__ = ["UserProfile", "Topic", "TopicContent"]