import uuid

import pytest

from sqlalchemy import select, delete

from backend.config import config

from backend.database.cloud_connection import (
    CloudSessionLocal
)

from backend.database.cloud_models import (
    User,
    GoogleAccount,
    PendingGoogleConnection
)

from backend.services.oauth_session_service import (
    create_oauth_session,
    consume_oauth_session,
    cancel_oauth_sessions
)

from backend.services.pending_google_service import (
    save_pending_google_connection,
    confirm_google_connection
)

from backend.services.google_disconnect_service import (
    disconnect_google_account
)


@pytest.fixture
def test_user(monkeypatch):

    monkeypatch.setattr(config, "PUBLIC_MODE", False)

    # Prevent real Google token revocation
    monkeypatch.setattr(
        "backend.services.google_disconnect_service.revoke_google_token",
        lambda token: True
    )

    telegram_id = -(10**15 + uuid.uuid4().int % 10**15)

    with CloudSessionLocal.begin() as db:

        user = User(
            telegram_user_id=telegram_id,
            first_name="OAuth Test User",
            is_active=True
        )

        db.add(user)

    try:
        yield telegram_id

    finally:

        with CloudSessionLocal.begin() as db:

            db.execute(
                delete(User).where(
                    User.telegram_user_id == telegram_id
                )
            )


def get_generation(telegram_id):

    with CloudSessionLocal() as db:

        return db.execute(
            select(User.google_auth_generation).where(
                User.telegram_user_id == telegram_id
            )
        ).scalar_one()


def create_consumed_session(telegram_id):

    login = create_oauth_session(telegram_id)

    session = consume_oauth_session(login["state"])

    assert session is not None

    return session


def save_pending(session):

    unique_id = uuid.uuid4().hex

    return save_pending_google_connection(
        telegram_user_id=session["telegram_user_id"],
        google_email=f"{unique_id}@example.com",
        google_subject=unique_id,
        tokens={
            "access_token": "fake-access-token",
            "refresh_token": "fake-refresh-token",
            "token_type": "Bearer"
        },
        expected_user_id=session["user_id"],
        google_auth_generation=session[
            "google_auth_generation"
        ]
    )


def test_initial_generation(test_user):

    assert get_generation(test_user) == 0


def test_generation_increment(test_user):

    create_oauth_session(test_user)

    assert get_generation(test_user) == 1

    create_oauth_session(test_user)

    assert get_generation(test_user) == 2


def test_old_session_invalidated(test_user):

    first = create_oauth_session(test_user)

    second = create_oauth_session(test_user)

    assert consume_oauth_session(
        first["state"]
    ) is None

    assert consume_oauth_session(
        second["state"]
    ) is not None


def test_oauth_state_single_use(test_user):

    login = create_oauth_session(test_user)

    assert consume_oauth_session(
        login["state"]
    ) is not None

    assert consume_oauth_session(
        login["state"]
    ) is None


def test_stale_callback_after_new_login(test_user):

    session = create_consumed_session(test_user)

    create_oauth_session(test_user)

    with pytest.raises(
        ValueError,
        match="no longer valid"
    ):

        save_pending(session)


def test_stale_callback_after_disconnect(test_user):

    session = create_consumed_session(test_user)

    disconnect_google_account(test_user)

    with pytest.raises(
        ValueError,
        match="no longer valid"
    ):

        save_pending(session)


def test_stale_callback_after_cancel(test_user):

    session = create_consumed_session(test_user)

    assert cancel_oauth_sessions(test_user) is True

    with pytest.raises(
        ValueError,
        match="no longer valid"
    ):

        save_pending(session)


def test_wrong_internal_user_id(test_user):

    session = create_consumed_session(test_user)

    session["user_id"] += 1

    with pytest.raises(
        ValueError,
        match="user mismatch"
    ):

        save_pending(session)


def test_valid_pending_connection(test_user):

    session = create_consumed_session(test_user)

    code = save_pending(session)

    assert len(code) == 32

    with CloudSessionLocal() as db:

        pending = db.execute(
            select(PendingGoogleConnection).where(
                PendingGoogleConnection.user_id
                == session["user_id"]
            )
        ).scalar_one()

        assert pending.google_auth_generation == (
            session["google_auth_generation"]
        )

        assert "fake-access-token" not in (
            pending.encrypted_tokens
        )


def test_confirmation_single_use(test_user):

    session = create_consumed_session(test_user)

    code = save_pending(session)

    result = confirm_google_connection(
        test_user,
        code
    )

    assert result["connected"] is True

    with pytest.raises(ValueError):

        confirm_google_connection(
            test_user,
            code
        )


def test_pending_invalidated_by_new_login(test_user):

    session = create_consumed_session(test_user)

    code = save_pending(session)

    create_oauth_session(test_user)

    with pytest.raises(ValueError):

        confirm_google_connection(
            test_user,
            code
        )


def test_disconnect_removes_account(test_user):

    session = create_consumed_session(test_user)

    code = save_pending(session)

    confirm_google_connection(
        test_user,
        code
    )

    result = disconnect_google_account(test_user)

    assert result["disconnected"] is True

    with CloudSessionLocal() as db:

        account = db.execute(
            select(GoogleAccount).where(
                GoogleAccount.user_id
                == session["user_id"]
            )
        ).scalar_one_or_none()

        assert account is None