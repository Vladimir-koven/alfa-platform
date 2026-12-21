from collections.abc import AsyncIterator

from sqlalchemy import URL, text
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from alfa_platform.core.config import Settings


class Database:
    """Manage asynchronous PostgreSQL connections and sessions."""

    def __init__(self, settings: Settings) -> None:
        database_url = URL.create(
            drivername="postgresql+asyncpg",
            username=settings.postgres_user,
            password=settings.postgres_password.get_secret_value(),
            host=settings.postgres_host,
            port=settings.postgres_port,
            database=settings.postgres_db,
        )

        self.engine = create_async_engine(
            database_url,
            echo=settings.debug,
            pool_pre_ping=True,
        )

        self.session_factory = async_sessionmaker(
            bind=self.engine,
            class_=AsyncSession,
            expire_on_commit=False,
        )

    async def get_session(self) -> AsyncIterator[AsyncSession]:
        """Provide a database session."""

        async with self.session_factory() as session:
            yield session

    async def check_connection(self) -> None:
        """Verify that the database is reachable."""

        async with self.engine.connect() as connection:
            await connection.execute(text("SELECT 1"))

    async def dispose(self) -> None:
        """Close all database connections."""

        await self.engine.dispose()
