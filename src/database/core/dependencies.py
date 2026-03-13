from collections.abc import AsyncGenerator

from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.core.db_dependency import DBDependency


async def get_db_session(request: Request) -> AsyncGenerator[AsyncSession, None]:
    """Возвращает асинхронную сессию для текущего запроса."""
    db: DBDependency = request.app.state["db"]
    async with db.db_session() as session:
        yield session
