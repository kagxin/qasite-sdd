"""Question schemas."""

from uuid import UUID

from pydantic import BaseModel, Field


class QuestionCreate(BaseModel):
    title: str = Field(..., min_length=10, max_length=200)
    body: str = Field(..., min_length=20)
    tags: list[str] = Field(default_factory=list, max_length=5)


class TagResponse(BaseModel):
    id: UUID
    name: str

    model_config = {"from_attributes": True}


class AuthorResponse(BaseModel):
    id: UUID
    username: str
    reputation: int

    model_config = {"from_attributes": True}


class QuestionListItem(BaseModel):
    id: UUID
    title: str
    vote_count: int
    answer_count: int
    author: AuthorResponse
    tags: list[TagResponse]
    created_at: str
    updated_at: str

    model_config = {"from_attributes": True}


class QuestionDetail(QuestionListItem):
    body: str
    body_html: str
    accepted_answer_id: UUID | None = None


class Pagination(BaseModel):
    page: int
    page_size: int
    total: int


class QuestionListResponse(BaseModel):
    data: list[QuestionListItem]
    pagination: Pagination
