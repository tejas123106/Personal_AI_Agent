
import uuid

import pytest
from sqlalchemy import text

from backend.database.cloud_connection import CloudSessionLocal

from backend.services.telegram_update_service import (
    save_telegram_update,
    complete_telegram_update,
    fail_telegram_update
)


@pytest.fixture
def update_id():

    test_id = 10**15 + uuid.uuid4().int % 10**15

    yield test_id

    # Remove only the synthetic test record
    with CloudSessionLocal.begin() as db:
        db.execute(
            text("""
                DELETE FROM public.telegram_updates
                WHERE update_id = :id
            """),
            {"id": test_id}
        )


def get_record(update_id):

    with CloudSessionLocal() as db:

        result = db.execute(
            text("""
                SELECT *
                FROM public.telegram_updates
                WHERE update_id = :id
            """),
            {"id": update_id}
        )

        row = result.mappings().first()

        return dict(row) if row else None


def mark_test_processing(update_id):

    with CloudSessionLocal.begin() as db:

        db.execute(
            text("""
                UPDATE public.telegram_updates
                SET status = 'processing',
                    attempts = 1,
                    processing_started_at = NOW()
                WHERE update_id = :id
            """),
            {"id": update_id}
        )


def test_save_update(update_id):

    payload = {
        "update_id": update_id,
        "test": True
    }

    assert save_telegram_update(payload) is True

    record = get_record(update_id)

    assert record is not None
    assert record["status"] == "pending"
    assert record["payload"] == payload


def test_duplicate_update(update_id):

    payload = {"update_id": update_id}

    assert save_telegram_update(payload) is True
    assert save_telegram_update(payload) is False


def test_invalid_update_id():

    with pytest.raises(ValueError):
        save_telegram_update({"update_id": -1})


def test_missing_update_id():

    with pytest.raises(ValueError):
        save_telegram_update({})


def test_complete_update(update_id):

    save_telegram_update({"update_id": update_id})

    mark_test_processing(update_id)

    assert complete_telegram_update(update_id, 1)

    record = get_record(update_id)

    assert record["status"] == "completed"
    assert record["payload"] is None
    assert record["processed_at"] is not None


def test_failed_update(update_id):

    save_telegram_update({"update_id": update_id})

    mark_test_processing(update_id)

    assert fail_telegram_update(
        update_id,
        1,
        False
    )

    record = get_record(update_id)

    assert record["status"] == "failed"
    assert record["payload"] is None


def test_stale_attempt(update_id):

    save_telegram_update({"update_id": update_id})

    mark_test_processing(update_id)

    assert complete_telegram_update(
        update_id,
        99
    ) is False

    record = get_record(update_id)

    assert record["status"] == "processing"


def test_completed_duplicate(update_id):

    payload = {"update_id": update_id}

    save_telegram_update(payload)

    mark_test_processing(update_id)

    complete_telegram_update(update_id, 1)

    assert save_telegram_update(payload) is False

    record = get_record(update_id)

    assert record["status"] == "completed"
    assert record["payload"] is None
