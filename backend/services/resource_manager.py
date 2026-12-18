
from contextlib import contextmanager
from threading import Lock, BoundedSemaphore

from backend.config import config

from backend.services.rate_limit_service import (
    RateLimitExceeded
)


active_users = set()

active_users_lock = Lock()

ai_slots = BoundedSemaphore(
    config.MAX_CONCURRENT_AI_REQUESTS
)


@contextmanager
def ai_request_slot(telegram_user_id: int):

    with active_users_lock:

        if telegram_user_id in active_users:

            raise RateLimitExceeded(
                "You already have a request "
                "in progress."
            )

        active_users.add(
            telegram_user_id
        )

    acquired = False

    try:

        acquired = ai_slots.acquire(
            blocking=False
        )

        if not acquired:

            raise RateLimitExceeded(
                "The AI server is busy. "
                "Please try again shortly."
            )

        yield

    finally:

        if acquired:
            ai_slots.release()

        with active_users_lock:

            active_users.discard(
                telegram_user_id
            )
