# app/schemas/user_profile.py
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


# --------------------------------------
# Base shared fields
# --------------------------------------
class UserProfileBase(BaseModel):
    display_name: Optional[str] = None
    age: Optional[int] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    status: Optional[str] = None  # e.g. ACTIVE / INACTIVE

    # Needed for SQLAlchemy -> Pydantic conversion
    model_config = ConfigDict(from_attributes=True)


# --------------------------------------
# Used when creating a new profile in code
# (repository.create_for_uid)
# --------------------------------------
class UserProfileCreate(UserProfileBase):
    pass


# --------------------------------------
# Used for PATCH/PUT from the client
# (service.update_me → repository.update)
# --------------------------------------
class UserProfileUpdate(UserProfileBase):
    pass


# --------------------------------------
# Shape returned to the client
# (service._to_read_schema → router response_model)
# --------------------------------------
class UserProfileRead(UserProfileBase):
    id: str           # UUID as string
    uid: str          # Firebase UID
    created_at: datetime
    updated_at: datetime

    # Convenience for Flutter:
    # profile.isComplete
    is_complete: bool

    model_config = ConfigDict(from_attributes=True)