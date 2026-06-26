"""Seed script to populate the database with initial data."""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import async_session, engine, Base
from app.models.tag import Tag


INITIAL_TAGS = [
    {"name": "python", "description": "Python 编程语言相关问题"},
    {"name": "javascript", "description": "JavaScript 编程语言相关问题"},
    {"name": "typescript", "description": "TypeScript 编程语言相关问题"},
    {"name": "vue", "description": "Vue.js 框架相关问题"},
    {"name": "react", "description": "React 框架相关问题"},
    {"name": "fastapi", "description": "FastAPI 框架相关问题"},
    {"name": "sql", "description": "SQL 数据库相关问题"},
    {"name": "postgresql", "description": "PostgreSQL 数据库相关问题"},
    {"name": "git", "description": "Git 版本控制相关问题"},
    {"name": "docker", "description": "Docker 容器化相关问题"},
    {"name": "linux", "description": "Linux 系统相关问题"},
    {"name": "css", "description": "CSS 样式相关问题"},
    {"name": "html", "description": "HTML 标记语言相关问题"},
    {"name": "api", "description": "API 设计与开发相关问题"},
    {"name": "async", "description": "异步编程相关问题"},
]


async def seed():
    """Seed the database with initial tags."""
    async with async_session() as session:
        for tag_data in INITIAL_TAGS:
            tag = Tag(**tag_data)
            session.add(tag)
        await session.commit()
    print(f"✅ 已创建 {len(INITIAL_TAGS)} 个初始标签")


if __name__ == "__main__":
    asyncio.run(seed())
