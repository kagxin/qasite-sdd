"""Vote model."""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import String, SmallInteger, DateTime, ForeignKey, CheckConstraint, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Vote(Base):
    """Vote model for QASite."""

    __tablename__ = "votes"
    __table_args__ = (
        CheckConstraint("target_type IN ('question', 'answer')", name="check_target_type"),
        CheckConstraint("direction IN (1, -1)", name="check_direction"),
        UniqueConstraint("user_id", "target_type", "target_id", name="unique_vote"),
    )

    id: Mapped[UUID] = mapped_column(
        primary_key=True,
        default=uuid4,
    )
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
    )
    target_type: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
    )
    target_id: Mapped[UUID] = mapped_column(
        nullable=False,
    )
    direction: Mapped[int] = mapped_column(
        SmallInteger,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
    )
