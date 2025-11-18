# app/models/user_profile.py
import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String
from sqlalchemy.dialects.postgresql import UUID

from app.core.db import Base


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True,
    )

    uid = Column(String(128), unique=True, index=True, nullable=False)

    display_name = Column(String(256), nullable=True)
    age = Column(Integer, nullable=True)
    phone = Column(String(32), nullable=True)
    email = Column(String(320), nullable=True)

    status = Column(String(32), nullable=False, default="ACTIVE")

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )