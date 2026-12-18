
from functools import lru_cache

from supabase import create_client, Client

from backend.config import config


@lru_cache(maxsize=1)
def get_storage_client() -> Client:

    if not config.SUPABASE_URL:

        raise ValueError(
            "Supabase URL is missing."
        )

    if not config.SUPABASE_SERVICE_KEY:

        raise ValueError(
            "Supabase service key is missing."
        )

    return create_client(
        config.SUPABASE_URL,
        config.SUPABASE_SERVICE_KEY
    )
