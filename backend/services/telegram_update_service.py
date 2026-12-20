
import json

from sqlalchemy import text

from backend.config import config
from backend.database.cloud_connection import CloudSessionLocal


def save_telegram_update(payload: dict) -> bool:

    update_id = payload.get("update_id")

    if type(update_id) is not int or update_id < 0:
        raise ValueError("Invalid Telegram update ID")

    with CloudSessionLocal.begin() as db:

        result = db.execute(
            text("""
                INSERT INTO public.telegram_updates (
                    update_id,
                    payload,
                    status
                )
                VALUES (
                    :update_id,
                    CAST(:payload AS JSONB),
                    'pending'
                )
                ON CONFLICT (update_id) DO NOTHING
                RETURNING update_id
            """),
            {
                "update_id": update_id,
                "payload": json.dumps(payload)
            }
        )

        inserted = result.scalar_one_or_none()

        return inserted is not None


def claim_next_update():

    with CloudSessionLocal.begin() as db:

        result = db.execute(
            text("""
                WITH next_update AS (
                    SELECT update_id
                    FROM public.telegram_updates
                    WHERE status = 'pending'
                    AND next_attempt_at <= NOW()
                    ORDER BY created_at, update_id
                    LIMIT 1
                    FOR UPDATE SKIP LOCKED
                )
                UPDATE public.telegram_updates AS t
                SET
                    status = 'processing',
                    attempts = attempts + 1,
                    processing_started_at = NOW(),
                    updated_at = NOW()
                FROM next_update
                WHERE t.update_id = next_update.update_id
                RETURNING
                    t.update_id,
                    t.payload,
                    t.attempts
            """)
        )

        row = result.mappings().first()

        return dict(row) if row else None


def complete_telegram_update(
    update_id: int,
    attempt: int
):

    with CloudSessionLocal.begin() as db:

        result = db.execute(
            text("""
                UPDATE public.telegram_updates
                SET
                    status = 'completed',
                    payload = NULL,
                    processed_at = NOW(),
                    updated_at = NOW(),
                    processing_started_at = NULL
                WHERE update_id = :update_id
                AND status = 'processing'
                AND attempts = :attempt
            """),
            {
                "update_id": update_id,
                "attempt": attempt
            }
        )

        return result.rowcount == 1


def fail_telegram_update(
    update_id: int,
    attempt: int,
    retry_safe: bool = False
):

    should_retry = (
        retry_safe
        and attempt < config.TELEGRAM_MAX_RETRIES
    )

    with CloudSessionLocal.begin() as db:

        result = db.execute(
            text("""
                UPDATE public.telegram_updates
                SET
                    status = CASE
                        WHEN :retry THEN 'pending'
                        ELSE 'failed'
                    END,
                    payload = CASE
                        WHEN :retry THEN payload
                        ELSE NULL
                    END,
                    next_attempt_at = NOW()
                        + make_interval(secs => :delay),
                    processing_started_at = NULL,
                    updated_at = NOW()
                WHERE update_id = :update_id
                AND status = 'processing'
                AND attempts = :attempt
            """),
            {
                "update_id": update_id,
                "attempt": attempt,
                "retry": should_retry,
                "delay": config.TELEGRAM_RETRY_DELAY_SECONDS
            }
        )

        return result.rowcount == 1


def cleanup_old_updates():

    with CloudSessionLocal.begin() as db:

        result = db.execute(
            text("""
                DELETE FROM public.telegram_updates
                WHERE status IN ('completed', 'failed')
                AND updated_at < NOW()
                    - make_interval(days => :days)
            """),
            {
                "days": config.TELEGRAM_UPDATE_RETENTION_DAYS
            }
        )

        return result.rowcount


def recover_interrupted_updates():

    with CloudSessionLocal.begin() as db:

        result = db.execute(
            text("""
                UPDATE public.telegram_updates
                SET
                    status = 'failed',
                    payload = NULL,
                    processing_started_at = NULL,
                    updated_at = NOW()
                WHERE status = 'processing'
                AND processing_started_at < NOW()
                    - make_interval(secs => :timeout)
            """),
            {
                "timeout": (
                    config.TELEGRAM_PROCESSING_TIMEOUT_SECONDS
                    + 60
                )
            }
        )

        return result.rowcount


def expire_pending_updates():

    with CloudSessionLocal.begin() as db:

        result = db.execute(
            text("""
                UPDATE public.telegram_updates
                SET
                    status = 'failed',
                    payload = NULL,
                    processing_started_at = NULL,
                    updated_at = NOW()
                WHERE status = 'pending'
                AND created_at < NOW() - make_interval(
                    hours => :retention_hours
                )
            """),
            {
                "retention_hours":
                    config.TELEGRAM_PENDING_RETENTION_HOURS
            }
        )

        return result.rowcount


def clear_user_telegram_updates(telegram_user_id: int):

    with CloudSessionLocal.begin() as db:

        result = db.execute(
            text("""
                UPDATE public.telegram_updates
                SET
                    status = 'failed',
                    payload = NULL,
                    processing_started_at = NULL,
                    updated_at = NOW()
                WHERE status IN ('pending', 'processing')
                AND payload -> 'message' -> 'from' ->> 'id'
                    = :telegram_user_id
            """),
            {
                "telegram_user_id": str(telegram_user_id)
            }
        )

        return result.rowcount
