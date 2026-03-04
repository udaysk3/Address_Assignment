from collections.abc import Generator

from sqlmodel import Session, SQLModel, create_engine

from .config import get_settings


settings = get_settings()

# SQLite is fine for this exercise. For something larger we would probably
# add connection pooling and separate read/write access.
engine = create_engine(
    settings.database_url,
    echo=False,
    connect_args={"check_same_thread": False},
)


def init_db() -> None:
    """Create database tables if they do not exist yet."""

    SQLModel.metadata.create_all(bind=engine)


def get_session() -> Generator[Session, None, None]:
    """FastAPI dependency that yields a database session."""

    with Session(engine) as session:
        yield session


