"""Vote routes."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.middleware.auth import get_current_user
from app.models.answer import Answer
from app.models.question import Question
from app.models.reputation import ReputationLog
from app.models.user import User
from app.models.vote import Vote
from app.schemas.vote import VoteRequest

router = APIRouter()

REPUTATION_CHANGES = {
    "question_up": 5,
    "question_down": -2,
    "answer_up": 10,
    "answer_down": -2,
}


async def _get_target(db: AsyncSession, target_type: str, target_id: UUID) -> Question | Answer:
    """Fetch the vote target (question or answer) or raise 404."""
    if target_type == "question":
        result = await db.execute(
            select(Question).where(Question.id == target_id, Question.is_deleted == False)  # noqa: E712
        )
    else:
        result = await db.execute(
            select(Answer).where(Answer.id == target_id, Answer.is_deleted == False)  # noqa: E712
        )
    target = result.scalar_one_or_none()
    if target is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{target_type.capitalize()} not found",
        )
    return target


async def _update_reputation(
    db: AsyncSession,
    user_id: UUID,
    change: int,
    reason: str,
    source_type: str,
    source_id: UUID,
) -> None:
    """Create a reputation log entry and update user reputation."""
    log = ReputationLog(
        user_id=user_id,
        change=change,
        reason=reason,
        source_type=source_type,
        source_id=source_id,
    )
    db.add(log)
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user:
        user.reputation += change


@router.post("", status_code=status.HTTP_201_CREATED)
async def cast_vote(
    body: VoteRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    """Vote on a question or answer.

    direction: 1 for upvote, -1 for downvote.
    """
    if body.direction == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Direction must be 1 or -1",
        )

    target = await _get_target(db, body.target_type, body.target_id)

    # Cannot vote on own content
    author_id = target.author_id if hasattr(target, "author_id") else None
    if author_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot vote on your own content",
        )

    # Check for existing vote
    result = await db.execute(
        select(Vote).where(
            Vote.user_id == current_user.id,
            Vote.target_type == body.target_type,
            Vote.target_id == body.target_id,
        )
    )
    existing_vote = result.scalar_one_or_none()

    if existing_vote is not None:
        if existing_vote.direction == body.direction:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="You have already voted in this direction",
            )
        # Change vote direction
        old_direction = existing_vote.direction
        existing_vote.direction = body.direction
        delta = body.direction - old_direction  # e.g., -1 -> 1 = +2
        target.vote_count += delta

        # Reputation adjustment for the content author
        reason_key_old = f"{body.target_type}_{'up' if old_direction == 1 else 'down'}"
        reason_key_new = f"{body.target_type}_{'up' if body.direction == 1 else 'down'}"
        rep_old = REPUTATION_CHANGES.get(reason_key_old, 0)
        rep_new = REPUTATION_CHANGES.get(reason_key_new, 0)
        await _update_reputation(
            db, author_id, -rep_old + rep_new,
            reason=f"vote_changed_{body.target_type}",
            source_type=body.target_type,
            source_id=body.target_id,
        )
    else:
        # New vote
        vote = Vote(
            user_id=current_user.id,
            target_type=body.target_type,
            target_id=body.target_id,
            direction=body.direction,
        )
        db.add(vote)
        target.vote_count += body.direction

        reason_key = f"{body.target_type}_{'up' if body.direction == 1 else 'down'}"
        rep_change = REPUTATION_CHANGES.get(reason_key, 0)
        await _update_reputation(
            db, author_id, rep_change,
            reason=f"vote_{body.target_type}",
            source_type=body.target_type,
            source_id=body.target_id,
        )

    return {"message": "Vote recorded", "vote_count": target.vote_count}


@router.delete("/{target_type}/{target_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_vote(
    target_type: str,
    target_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    """Remove a vote from a question or answer."""
    if target_type not in ("question", "answer"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="target_type must be 'question' or 'answer'",
        )

    result = await db.execute(
        select(Vote).where(
            Vote.user_id == current_user.id,
            Vote.target_type == target_type,
            Vote.target_id == target_id,
        )
    )
    vote = result.scalar_one_or_none()
    if vote is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vote not found",
        )

    # Fetch the target to update vote_count
    target = await _get_target(db, target_type, target_id)
    target.vote_count -= vote.direction

    # Reverse reputation for the content author
    reason_key = f"{target_type}_{'up' if vote.direction == 1 else 'down'}"
    rep_change = REPUTATION_CHANGES.get(reason_key, 0)
    author_id = target.author_id
    await _update_reputation(
        db, author_id, -rep_change,
        reason=f"vote_removed_{target_type}",
        source_type=target_type,
        source_id=target_id,
    )

    await db.delete(vote)
