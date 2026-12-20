from backend.config import config


PUBLIC_COMMANDS = frozenset({
    "start",
    "help",
    "privacy",
    "accept",
    "privacy_status",
    "revoke_ai",
    "usage",
    "chat",
    "remember",
    "memories",
    "forget",
    "forget_all",
    "reset",
    "search",
    "youtube",
    "delete_account",
    "disconnect",
    "rag",
    "ragdoc",
    "documents",
    "document",
    "delete_document"
})


PUBLIC_GOOGLE_COMMANDS = frozenset({
    "gmail",
    "calendar",
    "connect",
    "confirm_google",
    "google_status"
})


def is_public_command_allowed(command: str):

    command = command.lower().strip()
    command = command.lstrip("/")
    command = command.split("@", 1)[0]

    if not config.PUBLIC_MODE:
        return True

    if command in PUBLIC_COMMANDS:
        return True

    if config.PUBLIC_GOOGLE_ENABLED:
        return command in PUBLIC_GOOGLE_COMMANDS

    return False