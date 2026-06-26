"""Tag and QuestionTag models."""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import String, Integer, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class QuestionTag(Base):
    """Association table for questions and tags."""

    __tablename__ = "question_tags"

    question_id: Mapped[UUID] = mapped_column(
        ForeignKey("questions.id"),
        primary_key=True,
    )
    tag_id: Mapped[UUID] = mapped_column(
        ForeignKey("tags.id"),
        primary_key=True,
    )


class Tag(Base):
    """Tag model for QASite."""

    __tablename__ = "tags"

    id: Mapped[UUID] = mapped_column(
        primary_key=True,
        default=uuid4,
    )
    name: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
    )
    description: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )
    question_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
    )

    # Relationships
    questions = relationship("Question", secondary="question_tags", back_populates="tags", lazy="selectin")
