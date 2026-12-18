
from backend.config import config

from backend.services.public_access_service import (
    is_public_command_allowed
)


def main():

    original_mode = config.PUBLIC_MODE

    try:

        config.PUBLIC_MODE = True

        allowed = [
            "/start",
            "/help",
            "/privacy",
            "/accept",
            "/privacy_status",
            "/revoke_ai",
            "/chat",
            "/remember",
            "/memories",
            "/forget",
            "/forget_all",
            "/usage",
            "/reset",
            "/search"
        ]

        for command in allowed:

            assert is_public_command_allowed(command), (
                f"Expected allowed command: {command}"
            )

        print("Allowed public commands: PASSED")

        blocked = [
            "/gmail",
            "/calendar",
            "/connect",
            "/youtube",
            "/multi",
            "/rag",
            "/ragdoc",
            "/unknown"
        ]

        for command in blocked:

            assert not is_public_command_allowed(command), (
                f"Unexpected allowed command: {command}"
            )

        print("Unsecured commands blocked: PASSED")

        assert is_public_command_allowed(
            "/chat@PersonalAIBot"
        )

        assert is_public_command_allowed(
            "/search@PersonalAIBot"
        )

        print("Telegram command normalization: PASSED")

        config.PUBLIC_MODE = False

        assert is_public_command_allowed("/gmail")
        assert is_public_command_allowed("/calendar")

        print("Private development mode: PASSED")

        print("\nAll public access tests passed!")

    finally:

        config.PUBLIC_MODE = original_mode


if __name__ == "__main__":
    main()
