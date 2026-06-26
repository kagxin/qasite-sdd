"""Answer schemas."""

from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.question import AuthorResponse


class AnswerCreate(BaseModel):
    body: str = Field(..., min_length=20)


class AnswerResponse(BaseModel):
    id: UUID
    body: str
    body_html: str
    question_id: UUID
    author: AuthorResponse
    vote_count: int
    is_accepted: bool
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}


class AnswerListResponse(BaseModel):
    data: list[AnswerResponse]
    total: int
