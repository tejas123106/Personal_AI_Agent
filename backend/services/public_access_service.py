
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
    "youtube"
})

def is_public_command_allowed(command: str):

    command = command.lower().strip()
    command = command.lstrip("/")
    command = command.split("@", 1)[0]

    if not config.PUBLIC_MODE:
        return True

    return command in PUBLIC_COMMANDS