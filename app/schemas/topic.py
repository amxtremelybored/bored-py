# app/schemas/topic.py
from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class TopicBase(BaseModel):
    name: str
    emoji: Optional[str] = None


class TopicRead(TopicBase):
    id: int
    is_content_loaded: bool
    content_loaded_at: Optional[datetime] = None

    class Config:
        orm_mode = True


class TopicContentRead(BaseModel):
    id: int
    topic_id: int
    content_index: int
    content: str

    class Config:
        orm_mode = True


class TopicWithContents(TopicRead):
    contents: List[TopicContentRead] = []