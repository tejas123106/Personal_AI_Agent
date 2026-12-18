
from sqlalchemy import create_engine, text
from backend.config import config


def test_connection():

    if not config.CLOUD_DATABASE_URL:
        raise ValueError(
            "CLOUD_DATABASE_URL is not configured."
        )

    engine = create_engine(
        config.CLOUD_DATABASE_URL,
        pool_pre_ping=True,
        connect_args={
            "sslmode": "require",
            "connect_timeout": 15
        }
    )

    try:

        with engine.connect() as connection:

            result = connection.execute(
                text("SELECT 1")
            )

            print("Database connection successful!")
            print("Connection test:", result.scalar())

            version = connection.execute(
                text("SELECT version()")
            )

            print("Database version:", version.scalar())

    finally:

        engine.dispose()


if __name__ == "__main__":

    try:
        test_connection()

    except Exception as error:
        print("Database connection failed!")
        print("Error type:", type(error).__name__)
        print("Error details:", error)
        raise SystemExit(1)
