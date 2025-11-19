from __future__ import annotations

import uuid
from sqlalchemy import Column, ForeignKey, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.core.db import Base


class UserTopicPreference(Base):
    __tablename__ = "user_topic_preference"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        nullable=False,
    )

    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("user_profile.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    topic_id = Column(
        UUID(as_uuid=True),
        ForeignKey("topic.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # 1, 2, 3 – order of preference
    rank = Column(Integer, nullable=False)

    # relationships
    user = relationship("UserProfile", back_populates="topic_preferences")
    topic = relationship("Topic", back_populates="user_preferences")