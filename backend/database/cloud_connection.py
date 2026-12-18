
from sqlalchemy import create_engine
from sqlalchemy.orm import (
    declarative_base,
    sessionmaker
)

from backend.config import config


if not config.CLOUD_DATABASE_URL:
    raise ValueError(
        "CLOUD_DATABASE_URL is not configured."
    )


cloud_engine = create_engine(
    config.CLOUD_DATABASE_URL,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=5,
    pool_recycle=300,
    connect_args={
    "sslmode": "require",
    "connect_timeout": 15,
    "options": "-c search_path=public,extensions"
}
)


CloudSessionLocal = sessionmaker(
    bind=cloud_engine,
    autocommit=False,
    autoflush=False
)


CloudBase = declarative_base()


def get_cloud_db():

    db = CloudSessionLocal()

    try:
        yield db

    finally:
        db.close()
