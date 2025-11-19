# app/models/topic.py
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Boolean,
    DateTime,
    ForeignKey,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.core.db import Base


class Topic(Base):
    __tablename__ = "topics"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(512), nullable=False, unique=True, index=True)
    emoji = Column(String(16), nullable=True)

    is_content_loaded = Column(Boolean, nullable=False, default=False)
    content_loaded_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    # Existing relationship → TopicContent
    contents = relationship(
        "TopicContent",
        back_populates="topic",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    # 🔹 NEW: reverse relationship → UserPreference.topic
    user_preferences = relationship(
        "UserPreference",
        back_populates="topic",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return (
            f"<Topic id={self.id} name={self.name!r} "
            f"loaded={self.is_content_loaded}>"
        )


class TopicContent(Base):
    __tablename__ = "topic_contents"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    topic_id = Column(
        Integer,
        ForeignKey("topics.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    content_index = Column(Integer, nullable=False)  # 0..19 for 20 items
    content = Column(Text, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    topic = relationship("Topic", back_populates="contents")

    __table_args__ = (
        UniqueConstraint("topic_id", "content_index", name="uq_topic_content_index"),
    )

    def __repr__(self) -> str:
        return f"<TopicContent topic_id={self.topic_id} idx={self.content_index}>"