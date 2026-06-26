"""Answer routes."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.middleware.auth import get_current_user
from app.models.answer import Answer
from app.models.question import Question
from app.models.user import User
from app.schemas.answer import AnswerCreate, AnswerListResponse, AnswerResponse
from app.schemas.question import AuthorResponse
from app.utils.markdown import render_markdown

router = APIRouter()


def _answer_to_response(a: Answer) -> AnswerResponse:
    return AnswerResponse(
        id=a.id,
        body=a.body,
        body_html=a.body_html,
        question_id=a.question_id,
        author=AuthorResponse(id=a.author.id, username=a.author.username, reputation=a.author.reputation),
        vote_count=a.vote_count,
        is_accepted=a.is_accepted,
        created_at=a.created_at.isoformat(),
        updated_at=a.updated_at.isoformat(),
    )


@router.post(
    "/questions/{question_id}/answers",
    response_model=AnswerResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_answer(
    question_id: UUID,
    body: AnswerCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> AnswerResponse:
    """Create an answer to a question."""
    # Verify question exists
    result = await db.execute(
        select(Question).where(Question.id == question_id, Question.is_deleted == False)  # noqa: E712
    )
    question = result.scalar_one_or_none()
    if question is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found",
        )

    body_html = render_markdown(body.body)

    answer = Answer(
        body=body.body,
        body_html=body_html,
        question_id=question_id,
        author_id=current_user.id,
    )
    db.add(answer)

    # Increment answer count on the question
    question.answer_count += 1

    await db.flush()
    await db.refresh(answer, attribute_names=["author"])

    return _answer_to_response(answer)


@router.get("/questions/{question_id}/answers", response_model=AnswerListResponse)
async def list_answers(
    question_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> AnswerListResponse:
    """List all answers for a question, sorted by votes descending."""
    # Verify question exists
    result = await db.execute(
        select(Question).where(Question.id == question_id, Question.is_deleted == False)  # noqa: E712
    )
    question = result.scalar_one_or_none()
    if question is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found",
        )

    # Get answers
    result = await db.execute(
        select(Answer)
        .where(Answer.question_id == question_id, Answer.is_deleted == False)  # noqa: E712
        .options(selectinload(Answer.author))
        .order_by(Answer.is_accepted.desc(), Answer.vote_count.desc(), Answer.created_at.asc())
    )
    answers = result.scalars().unique().all()

    # Count total
    count_result = await db.execute(
        select(func.count())
        .select_from(Answer)
        .where(Answer.question_id == question_id, Answer.is_deleted == False)  # noqa: E712
    )
    total = count_result.scalar_one()

    return AnswerListResponse(
        data=[_answer_to_response(a) for a in answers],
        total=total,
    )
