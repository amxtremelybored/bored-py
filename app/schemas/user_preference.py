# app/schemas/user_preference.py
from __future__ import annotations

from datetime import datetime
from typing import List

from pydantic import BaseModel


class UserPreferenceBase(BaseModel):
    topic_id: int


class UserPreferenceCreate(BaseModel):
    topic_ids: List[int]


class UserPreferenceRead(BaseModel):
    id: int
    topic_id: int
    created_at: datetime

    class Config:
        orm_mode = True


# Handy response: topics + their ids
class TopicPreferenceItem(BaseModel):
    id: int
    name: str
    emoji: str

    class Config:
        orm_mode = True


class UserPreferenceMeResponse(BaseModel):
    preferences: List[TopicPreferenceItem]