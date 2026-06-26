"""Vote schemas."""

from uuid import UUID

from pydantic import BaseModel, Field


class VoteRequest(BaseModel):
    target_type: str = Field(..., pattern="^(question|answer)$")
    target_id: UUID
    direction: int = Field(..., ge=-1, le=1)
