"""Question routes."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select, desc, asc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.middleware.auth import get_current_user, get_optional_user
from app.models.answer import Answer
from app.models.question import Question
from app.models.tag import QuestionTag, Tag
from app.models.user import User
from app.schemas.answer import AnswerResponse
from app.schemas.question import (
    AuthorResponse,
    QuestionCreate,
    QuestionDetail,
    QuestionListItem,
    QuestionListResponse,
    TagResponse,
)
from app.utils.markdown import render_markdown

router = APIRouter()


def _question_to_list_item(q: Question) -> QuestionListItem:
    return QuestionListItem(
        id=q.id,
        title=q.title,
        vote_count=q.vote_count,
        answer_count=q.answer_count,
        author=AuthorResponse(id=q.author.id, username=q.author.username, reputation=q.author.reputation),
        tags=[TagResponse(id=t.id, name=t.name) for t in q.tags],
        created_at=q.created_at.isoformat(),
        updated_at=q.updated_at.isoformat(),
    )


def _question_to_detail(q: Question) -> QuestionDetail:
    return QuestionDetail(
        id=q.id,
        title=q.title,
        body=q.body,
        body_html=q.body_html,
        vote_count=q.vote_count,
        answer_count=q.answer_count,
        accepted_answer_id=q.accepted_answer_id,
        author=AuthorResponse(id=q.author.id, username=q.author.username, reputation=q.author.reputation),
        tags=[TagResponse(id=t.id, name=t.name) for t in q.tags],
        created_at=q.created_at.isoformat(),
        updated_at=q.updated_at.isoformat(),
    )


@router.post("", response_model=QuestionDetail, status_code=status.HTTP_201_CREATED)
async def create_question(
    body: QuestionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> QuestionDetail:
    """Create a new question."""
    body_html = render_markdown(body.body)

    question = Question(
        title=body.title,
        body=body.body,
        body_html=body_html,
        author_id=current_user.id,
    )
    db.add(question)
    await db.flush()

    # Handle tags: find existing or create new ones
    for tag_name in body.tags:
        tag_name = tag_name.strip().lower()
        if not tag_name:
            continue
        result = await db.execute(select(Tag).where(Tag.name == tag_name))
        tag = result.scalar_one_or_none()
        if tag is None:
            tag = Tag(name=tag_name)
            db.add(tag)
            await db.flush()
        tag.question_count += 1
        question_tag = QuestionTag(question_id=question.id, tag_id=tag.id)
        db.add(question_tag)

    await db.flush()
    await db.refresh(question, attribute_names=["author", "tags"])

    return _question_to_detail(question)


@router.get("", response_model=QuestionListResponse)
async def list_questions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: str | None = Query(None, max_length=200),
    tag: str | None = Query(None, max_length=50),
    sort: str = Query("newest", pattern="^(newest|votes|active)$"),
    db: AsyncSession = Depends(get_db),
) -> QuestionListResponse:
    """List questions with pagination, search, tag filter, and sorting."""
    query = select(Question).where(Question.is_deleted == False)  # noqa: E712
    count_query = select(func.count()).select_from(Question).where(Question.is_deleted == False)  # noqa: E712

    # Search filter
    if search:
        search_filter = Question.title.ilike(f"%{search}%")
        query = query.where(search_filter)
        count_query = count_query.where(search_filter)

    # Tag filter
    if tag:
        tag_lower = tag.strip().lower()
        query = query.join(Question.tags).where(Tag.name == tag_lower)
        count_query = count_query.join(Question.tags).where(Tag.name == tag_lower)

    # Sorting
    if sort == "newest":
        query = query.order_by(desc(Question.created_at))
    elif sort == "votes":
        query = query.order_by(desc(Question.vote_count))
    elif sort == "active":
        query = query.order_by(desc(Question.updated_at))

    # Total count
    total_result = await db.execute(count_query)
    total = total_result.scalar_one()

    # Paginate
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)
    query = query.options(selectinload(Question.author), selectinload(Question.tags))

    result = await db.execute(query)
    questions = result.scalars().unique().all()

    return QuestionListResponse(
        data=[_question_to_list_item(q) for q in questions],
        pagination={"page": page, "page_size": page_size, "total": total},
    )


@router.get("/{question_id}", response_model=QuestionDetail)
async def get_question(
    question_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> QuestionDetail:
    """Get a question by ID with its body rendered."""
    result = await db.execute(
        select(Question)
        .where(Question.id == question_id, Question.is_deleted == False)  # noqa: E712
        .options(selectinload(Question.author), selectinload(Question.tags))
    )
    question = result.scalar_one_or_none()

    if question is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found",
        )

    return _question_to_detail(question)
