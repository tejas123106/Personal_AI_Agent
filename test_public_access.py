
from backend.config import config

from backend.services.public_access_service import (
    is_public_command_allowed
)


def main():

    original_public_mode = config.PUBLIC_MODE

    try:

        config.PUBLIC_MODE = True

        allowed_commands = [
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
            "/search",
            "/youtube"
        ]

        for command in allowed_commands:

            assert is_public_command_allowed(command), (
                f"Unexpected blocked command: {command}"
            )

        print("Allowed public commands: PASSED")

        blocked_commands = [
            "/gmail",
            "/calendar",
            "/connect",
            "/multi",
            "/rag",
            "/ragdoc",
            "/documents",
            "/document",
            "/delete_document",
            "/unknown"
        ]

        for command in blocked_commands:

            assert not is_public_command_allowed(command), (
                f"Unexpected allowed command: {command}"
            )

        print("Blocked public commands: PASSED")

        # Test command normalization.

        assert is_public_command_allowed(
            "/chat@PersonalAIBot"
        )

        assert is_public_command_allowed(
            "/search@PersonalAIBot"
        )

        assert is_public_command_allowed(
            "/youtube@PersonalAIBot"
        )

        print("Command normalization: PASSED")

        # Test private mode.

        config.PUBLIC_MODE = False

        assert is_public_command_allowed("/gmail")
        assert is_public_command_allowed("/calendar")
        assert is_public_command_allowed("/youtube")
        assert is_public_command_allowed("/rag")

        print("Private mode access: PASSED")

        print("\nAll public access tests passed.")

    finally:

        config.PUBLIC_MODE = original_public_mode


if __name__ == "__main__":

    main()
