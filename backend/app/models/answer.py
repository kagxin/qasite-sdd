"""Answer model."""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import String, Text, Integer, Boolean, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Answer(Base):
    """Answer model for QASite."""

    __tablename__ = "answers"

    id: Mapped[UUID] = mapped_column(
        primary_key=True,
        default=uuid4,
    )
    body: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    body_html: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    question_id: Mapped[UUID] = mapped_column(
        ForeignKey("questions.id"),
        nullable=False,
    )
    author_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
    )
    vote_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
    )
    is_accepted: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
    )
    is_deleted: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
    )

    # Relationships
    question = relationship("Question", back_populates="answers", foreign_keys=[question_id], lazy="selectin")
    author = relationship("User", back_populates="answers", lazy="selectin")
