from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from test_oauth_generation import (
    test_user,
    get_generation,
    create_consumed_session,
    save_pending
)

from backend.services.oauth_session_service import (
    create_oauth_session,
    consume_oauth_session
)

from backend.services.pending_google_service import (
    confirm_google_connection
)

from backend.services.google_disconnect_service import (
    disconnect_google_account
)


def run_concurrently(*operations):

    barrier = Barrier(len(operations))

    def execute(operation):

        barrier.wait(timeout=15)

        return operation()

    with ThreadPoolExecutor(
        max_workers=len(operations)
    ) as executor:

        futures = [
            executor.submit(execute, operation)
            for operation in operations
        ]

        return [
            future.result(timeout=60)
            for future in futures
        ]


def test_concurrent_login_requests(test_user):

    results = run_concurrently(
        lambda: create_oauth_session(test_user),
        lambda: create_oauth_session(test_user)
    )

    assert get_generation(test_user) == 2

    sessions = [
        consume_oauth_session(result["state"])
        for result in results
    ]

    valid_sessions = [
        session
        for session in sessions
        if session is not None
    ]

    assert len(valid_sessions) == 1

    assert (
        valid_sessions[0]["google_auth_generation"]
        == 2
    )


def test_concurrent_state_consumption(test_user):

    login = create_oauth_session(test_user)

    state = login["state"]

    results = run_concurrently(
        lambda: consume_oauth_session(state),
        lambda: consume_oauth_session(state)
    )

    valid_sessions = [
        result
        for result in results
        if result is not None
    ]

    assert len(valid_sessions) == 1


def test_concurrent_confirmation(test_user):

    session = create_consumed_session(test_user)

    code = save_pending(session)

    def confirm():

        try:

            result = confirm_google_connection(
                test_user,
                code
            )

            return result["connected"]

        except ValueError:

            return False

    results = run_concurrently(
        confirm,
        confirm
    )

    assert results.count(True) == 1

    assert results.count(False) == 1


def test_concurrent_disconnect_and_callback(test_user):

    session = create_consumed_session(test_user)

    def callback():

        try:

            return save_pending(session)

        except ValueError:

            return None

    results = run_concurrently(
        callback,
        lambda: disconnect_google_account(test_user)
    )

    confirmation_code = results[0]

    assert get_generation(test_user) == 2

    if confirmation_code is not None:

        try:

            confirm_google_connection(
                test_user,
                confirmation_code
            )

        except ValueError:

            pass

        else:

            raise AssertionError(
                "Disconnected authorization was accepted"
            )

    from sqlalchemy import select

    from backend.database.cloud_connection import (
        CloudSessionLocal
    )

    from backend.database.cloud_models import (
        PendingGoogleConnection,
        GoogleAccount
    )

    with CloudSessionLocal() as db:

        pending = db.execute(
            select(PendingGoogleConnection).where(
                PendingGoogleConnection.user_id
                == session["user_id"]
            )
        ).scalar_one_or_none()

        account = db.execute(
            select(GoogleAccount).where(
                GoogleAccount.user_id
                == session["user_id"]
            )
        ).scalar_one_or_none()

        assert pending is None

        assert account is None