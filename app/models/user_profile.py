# app/models/user_profile.py

from sqlalchemy.orm import relationship
from app.core.db import Base
from sqlalchemy import Column, String, Integer, DateTime, func
from sqlalchemy.dialects.postgresql import UUID
import uuid

class UserProfile(Base):
    __tablename__ = "user_profiles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    uid = Column(String, unique=True, index=True, nullable=False)

    display_name = Column(String, nullable=True)
    age = Column(Integer, nullable=True)
    phone = Column(String, nullable=True)
    email = Column(String, nullable=True)
    status = Column(String, nullable=False, default="ACTIVE")

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )

    # 🔹 THIS is the missing side that fixes your error
    preferences = relationship(
        "UserPreference",
        back_populates="user_profile",
        cascade="all, delete-orphan",
    )