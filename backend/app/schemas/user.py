"""User schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class UserProfile(BaseModel):
    id: UUID
    username: str
    reputation: int
    created_at: datetime

    model_config = {"from_attributes": True}


class UserPublicProfile(BaseModel):
    id: UUID
    username: str
    reputation: int
    question_count: int
    answer_count: int
    created_at: datetime

    model_config = {"from_attributes": True}


class ReputationLogItem(BaseModel):
    id: UUID
    change: int
    reason: str
    source_type: str | None = None
    source_id: UUID | None = None
    created_at: datetime

    model_config = {"from_attributes": True}
