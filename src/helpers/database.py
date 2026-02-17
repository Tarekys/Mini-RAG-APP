from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from helpers.config import get_settings

settings = get_settings()

DATABASE_URL = settings.DATABASE_URL

# Create the async engine
engine = create_async_engine(DATABASE_URL, echo=False, future=True)

# Create the base class for declarative models
class Base(DeclarativeBase):
    pass

# Create async session factory
async_session_factory = async_sessionmaker(
    engine, 
    class_=AsyncSession, 
    expire_on_commit=False
)

async def init_db():
    """Initialize database tables"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def get_session() -> AsyncSession:
    """Dependency for getting async database session"""
    async with async_session_factory() as session:
        yield session
