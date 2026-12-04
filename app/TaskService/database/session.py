
from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from core.config import settings


# Create database engine
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True
)


# Configure database sessions
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False
)


# Provide a database session
def get_db() -> Generator[Session, None, None]:
    with SessionLocal() as db:
        yield db
