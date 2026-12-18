
from backend.services.user_service import (
    register_user,
    get_user,
    count_users
)

from backend.database.cloud_connection import (
    CloudSessionLocal
)

from backend.database.cloud_models import User
from sqlalchemy import delete


# Reserved synthetic ID for testing
TEST_USER_ID = -999999999


try:

    print("Testing user registration...")

    user = register_user(
        telegram_user_id=TEST_USER_ID,
        username="test_user",
        first_name="Test",
        last_name="User",
        language_code="en"
    )

    print("Registered user:", user)

    print("\nTesting existing user...")

    existing_user = get_user(TEST_USER_ID)

    assert existing_user is not None
    assert existing_user["id"] == user["id"]

    print("Existing user found!")

    print("\nTesting duplicate registration...")

    duplicate = register_user(
        telegram_user_id=TEST_USER_ID,
        username="updated_test_user",
        first_name="Test"
    )

    assert duplicate["id"] == user["id"]

    print("Duplicate account prevented!")

    print("\nTotal registered users:", count_users())

    print("\nAll registration tests passed!")

finally:

    # Remove the synthetic test account
    with CloudSessionLocal.begin() as db:

        db.execute(
            delete(User).where(
                User.telegram_user_id == TEST_USER_ID
            )
        )

    print("Test account cleaned up.")
