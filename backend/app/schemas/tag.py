"""Tag schemas."""

from uuid import UUID

from pydantic import BaseModel


class TagItem(BaseModel):
    id: UUID
    name: str
    description: str | None = None
    question_count: int

    model_config = {"from_attributes": True}


class TagListResponse(BaseModel):
    data: list[TagItem]
    total: int
