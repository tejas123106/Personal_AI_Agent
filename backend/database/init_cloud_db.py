
from sqlalchemy import inspect, text

from backend.database.cloud_connection import (
    cloud_engine,
    CloudBase
)

from backend.database import cloud_models


def initialize_database():

    protected_tables = [
    "users",
    "google_accounts",
    "oauth_sessions",
    "pending_google_connections",
    "documents",
    "document_chunks",
    "conversations",
    "conversation_messages",
    "user_memories",
    "user_consents",
    "user_usage",
    "global_usage"
]
    with cloud_engine.begin() as connection:

        CloudBase.metadata.create_all(
            bind=connection
        )

        for table in protected_tables:

            connection.execute(
                text(
                    f"ALTER TABLE public.{table} "
                    "ENABLE ROW LEVEL SECURITY"
                )
            )

            connection.execute(
                text(
                    f"REVOKE ALL ON TABLE public.{table} "
                    "FROM PUBLIC, anon, authenticated"
                )
            )

    print("Cloud database initialized successfully!")

    inspector = inspect(cloud_engine)

    tables = inspector.get_table_names(
        schema="public"
    )

    print("\nAvailable tables:")

    for table in tables:
        print("-", table)


if __name__ == "__main__":

    initialize_database()
