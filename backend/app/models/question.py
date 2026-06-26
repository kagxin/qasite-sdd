"""Question model."""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import String, Text, Integer, Boolean, DateTime, ForeignKey, Column, func
from sqlalchemy.dialects.postgresql import TSVECTOR
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Question(Base):
    """Question model for QASite."""

    __tablename__ = "questions"

    id: Mapped[UUID] = mapped_column(
        primary_key=True,
        default=uuid4,
    )
    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )
    body: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    body_html: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    search_vector = Column(
        TSVECTOR,
    )
    author_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
    )
    vote_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
    )
    answer_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
    )
    accepted_answer_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("answers.id"),
        nullable=True,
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
    author = relationship("User", back_populates="questions", lazy="selectin")
    answers = relationship("Answer", back_populates="question", foreign_keys="[Answer.question_id]", lazy="selectin")
    accepted_answer = relationship("Answer", foreign_keys=[accepted_answer_id], lazy="selectin")
    tags = relationship("Tag", secondary="question_tags", back_populates="questions", lazy="selectin")
