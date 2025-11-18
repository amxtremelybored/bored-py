# app/repositories/topic_repository.py
from __future__ import annotations

from datetime import datetime, timezone
from typing import List, Optional

from sqlalchemy.orm import Session

from app.models.topic import Topic, TopicContent


class TopicRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    # ─────────────────────────────
    # Topic helpers
    # ─────────────────────────────
    def get_by_name(self, name: str) -> Optional[Topic]:
        return (
            self.db.query(Topic)
            .filter(Topic.name == name)
            .one_or_none()
        )

    def list_topics(self) -> List[Topic]:
        return (
            self.db.query(Topic)
            .order_by(Topic.name.asc())
            .all()
        )

    def get_topic_with_contents(self, name: str) -> Optional[Topic]:
        # relationship is "selectin" so this will lazy-load efficiently
        return self.get_by_name(name)

    def get_or_create_topic(self, name: str, emoji: Optional[str]) -> Topic:
        topic = self.get_by_name(name)
        utc_now = datetime.now(timezone.utc)

        if topic is None:
            topic = Topic(
                name=name,
                emoji=emoji,
                is_content_loaded=False,
                content_loaded_at=None,
                created_at=utc_now,
                updated_at=utc_now,
            )
            self.db.add(topic)
            self.db.flush()  # to get topic.id
        else:
            if emoji and topic.emoji != emoji:
                topic.emoji = emoji
            topic.updated_at = utc_now

        return topic

    # ─────────────────────────────
    # Content management
    # ─────────────────────────────
    def replace_contents(self, topic: Topic, contents: List[str]) -> Topic:
        """
        Delete existing content rows for topic and insert new content list.
        Also flags topic as content_loaded with timestamp.
        """
        # delete old
        (
            self.db.query(TopicContent)
            .filter(TopicContent.topic_id == topic.id)
            .delete()
        )

        # insert new
        for idx, text in enumerate(contents):
            tc = TopicContent(
                topic_id=topic.id,
                content_index=idx,
                content=text,
            )
            self.db.add(tc)

        utc_now = datetime.now(timezone.utc)
        topic.is_content_loaded = True
        topic.content_loaded_at = utc_now
        topic.updated_at = utc_now

        self.db.commit()
        self.db.refresh(topic)
        return topic