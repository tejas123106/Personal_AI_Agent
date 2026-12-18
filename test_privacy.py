
from uuid import uuid4

from sqlalchemy import delete

from backend.database.cloud_connection import (
    CloudSessionLocal
)

from backend.database.cloud_models import User

from backend.services.privacy_service import (
    get_user_consent,
    accept_privacy_policy,
    revoke_external_ai_consent,
    require_external_ai_consent
)


def main():

    user_a = -(uuid4().int % 10**15 + 1)
    user_b = -(uuid4().int % 10**15 + 1)

    try:

        with CloudSessionLocal.begin() as db:

            db.add_all([
                User(
                    telegram_user_id=user_a,
                    username="privacy_test_a",
                    is_active=True
                ),
                User(
                    telegram_user_id=user_b,
                    username="privacy_test_b",
                    is_active=True
                )
            ])

        assert not get_user_consent(
            user_a
        )["accepted"]

        print("Default consent denied: PASSED")

        accept_privacy_policy(user_a, False)

        assert get_user_consent(
            user_a
        )["accepted"]

        assert not get_user_consent(
            user_a
        )["external_ai_allowed"]

        print("Privacy acceptance: PASSED")

        accept_privacy_policy(user_a, True)

        require_external_ai_consent(user_a)

        print("External AI consent: PASSED")

        assert not get_user_consent(
            user_b
        )["external_ai_allowed"]

        print("Cross-user consent isolation: PASSED")

        revoke_external_ai_consent(user_a)

        try:

            require_external_ai_consent(user_a)

        except PermissionError:

            print("Consent revocation: PASSED")

        else:

            raise AssertionError(
                "Revoked consent was not blocked."
            )

        print("\nAll privacy tests passed!")

    finally:

        with CloudSessionLocal.begin() as db:

            db.execute(
                delete(User).where(
                    User.telegram_user_id.in_(
                        [user_a, user_b]
                    )
                )
            )

        print("Temporary test data removed.")


if __name__ == "__main__":

    main()
