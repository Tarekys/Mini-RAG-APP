from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession


async def get_db_session(request: Request) -> AsyncSession:
    """
    Dependency to get an async database session from the app-level db_client.
    The session is automatically closed after the request finishes.
    """
    async with request.app.db_client() as session:
        yield session
