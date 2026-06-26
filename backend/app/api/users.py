"""User routes."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.middleware.auth import get_current_user
from app.models.answer import Answer
from app.models.question import Question
from app.models.reputation import ReputationLog
from app.models.user import User
from app.schemas.answer import AnswerResponse
from app.schemas.question import (
    AuthorResponse,
    QuestionListItem,
    QuestionListResponse,
    TagResponse,
)
from app.schemas.user import ReputationLogItem, UserProfile, UserPublicProfile

router = APIRouter()


def _user_to_profile(user: User) -> UserProfile:
    return UserProfile(
        id=user.id,
        username=user.username,
        reputation=user.reputation,
        created_at=user.created_at,
    )


@router.get("/me", response_model=UserProfile)
async def get_me(
    current_user: User = Depends(get_current_user),
) -> UserProfile:
    """Get the current authenticated user's profile."""
    return _user_to_profile(current_user)


@router.get("/{user_id}", response_model=UserPublicProfile)
async def get_user(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> UserPublicProfile:
    """Get a user's public profile."""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    # Count questions and answers
    q_count_result = await db.execute(
        select(func.count())
        .select_from(Question)
        .where(Question.author_id == user_id, Question.is_deleted == False)  # noqa: E712
    )
    question_count = q_count_result.scalar_one()

    a_count_result = await db.execute(
        select(func.count())
        .select_from(Answer)
        .where(Answer.author_id == user_id, Answer.is_deleted == False)  # noqa: E712
    )
    answer_count = a_count_result.scalar_one()

    return UserPublicProfile(
        id=user.id,
        username=user.username,
        reputation=user.reputation,
        question_count=question_count,
        answer_count=answer_count,
        created_at=user.created_at,
    )


@router.get("/{user_id}/questions", response_model=QuestionListResponse)
async def get_user_questions(
    user_id: UUID,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
) -> QuestionListResponse:
    """Get questions created by a user."""
    # Verify user exists
    user_result = await db.execute(select(User).where(User.id == user_id))
    if user_result.scalar_one_or_none() is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    base_filter = Question.author_id == user_id and Question.is_deleted == False  # noqa: E712
    # Use proper SQLAlchemy and_
    from sqlalchemy import and_

    base_filter = and_(Question.author_id == user_id, Question.is_deleted == False)  # noqa: E712

    count_result = await db.execute(
        select(func.count()).select_from(Question).where(base_filter)
    )
    total = count_result.scalar_one()

    offset = (page - 1) * page_size
    result = await db.execute(
        select(Question)
        .where(base_filter)
        .options(selectinload(Question.author), selectinload(Question.tags))
        .order_by(Question.created_at.desc())
        .offset(offset)
        .limit(page_size)
    )
    questions = result.scalars().unique().all()

    return QuestionListResponse(
        data=[
            QuestionListItem(
                id=q.id,
                title=q.title,
                vote_count=q.vote_count,
                answer_count=q.answer_count,
                author=AuthorResponse(
                    id=q.author.id,
                    username=q.author.username,
                    reputation=q.author.reputation,
                ),
                tags=[TagResponse(id=t.id, name=t.name) for t in q.tags],
                created_at=q.created_at.isoformat(),
                updated_at=q.updated_at.isoformat(),
            )
            for q in questions
        ],
        pagination={"page": page, "page_size": page_size, "total": total},
    )


@router.get("/{user_id}/answers")
async def get_user_answers(
    user_id: UUID,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Get answers created by a user."""
    from sqlalchemy import and_

    # Verify user exists
    user_result = await db.execute(select(User).where(User.id == user_id))
    if user_result.scalar_one_or_none() is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    base_filter = and_(Answer.author_id == user_id, Answer.is_deleted == False)  # noqa: E712

    count_result = await db.execute(
        select(func.count()).select_from(Answer).where(base_filter)
    )
    total = count_result.scalar_one()

    offset = (page - 1) * page_size
    result = await db.execute(
        select(Answer)
        .where(base_filter)
        .options(selectinload(Answer.author))
        .order_by(Answer.created_at.desc())
        .offset(offset)
        .limit(page_size)
    )
    answers = result.scalars().unique().all()

    return {
        "data": [
            AnswerResponse(
                id=a.id,
                body=a.body,
                body_html=a.body_html,
                question_id=a.question_id,
                author=AuthorResponse(
                    id=a.author.id,
                    username=a.author.username,
                    reputation=a.author.reputation,
                ),
                vote_count=a.vote_count,
                is_accepted=a.is_accepted,
                created_at=a.created_at.isoformat(),
                updated_at=a.updated_at.isoformat(),
            )
            for a in answers
        ],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.get("/{user_id}/reputation", response_model=list[ReputationLogItem])
async def get_user_reputation(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> list[ReputationLogItem]:
    """Get a user's reputation change log."""
    # Verify user exists
    user_result = await db.execute(select(User).where(User.id == user_id))
    if user_result.scalar_one_or_none() is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    result = await db.execute(
        select(ReputationLog)
        .where(ReputationLog.user_id == user_id)
        .order_by(ReputationLog.created_at.desc())
    )
    logs = result.scalars().all()

    return [
        ReputationLogItem(
            id=log.id,
            change=log.change,
            reason=log.reason,
            source_type=log.source_type,
            source_id=log.source_id,
            created_at=log.created_at,
        )
        for log in logs
    ]
