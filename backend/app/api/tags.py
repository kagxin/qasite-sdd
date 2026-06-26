"""Tag routes."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.tag import Tag
from app.schemas.tag import TagItem, TagListResponse

router = APIRouter()


@router.get("", response_model=TagListResponse)
async def list_tags(
    search: str | None = Query(None, max_length=50),
    db: AsyncSession = Depends(get_db),
) -> TagListResponse:
    """List all tags sorted by popularity (question_count descending)."""
    query = select(Tag)
    count_query = select(func.count()).select_from(Tag)

    if search:
        search_lower = search.strip().lower()
        filter_cond = Tag.name.ilike(f"%{search_lower}%")
        query = query.where(filter_cond)
        count_query = count_query.where(filter_cond)

    # Total count
    total_result = await db.execute(count_query)
    total = total_result.scalar_one()

    # Sorted by question count descending, then name ascending
    query = query.order_by(Tag.question_count.desc(), Tag.name.asc())

    result = await db.execute(query)
    tags = result.scalars().all()

    return TagListResponse(
        data=[
            TagItem(
                id=tag.id,
                name=tag.name,
                description=tag.description,
                question_count=tag.question_count,
            )
            for tag in tags
        ],
        total=total,
    )
