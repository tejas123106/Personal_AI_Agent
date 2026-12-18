
from sqlalchemy import text

from backend.database.cloud_connection import (
    cloud_engine
)


def main():

    print("Testing Supabase pgvector...\n")

    with cloud_engine.connect() as connection:

        extension = connection.execute(
            text("""
                SELECT extversion
                FROM pg_extension
                WHERE extname = 'vector'
            """)
        ).scalar_one_or_none()

        assert extension is not None, (
            "pgvector extension is not enabled."
        )

        print("pgvector version:", extension)

        print("Extension availability: PASSED")

        dimension = connection.execute(
            text("""
                SELECT extensions.vector_dims(
                    '[1,2,3]'::extensions.vector
                )
            """)
        ).scalar_one()

        assert dimension == 3

        print("Vector dimension test: PASSED")

        similarity = connection.execute(
            text("""
                SELECT 1 - (
                    '[1,0,0]'::extensions.vector
                    OPERATOR(extensions.<=>)
                    '[1,0,0]'::extensions.vector
                )
            """)
        ).scalar_one()

        assert abs(float(similarity) - 1.0) < 1e-6

        print("Vector similarity test: PASSED")

        print("\nAll pgvector tests passed!")


if __name__ == "__main__":
    main()
