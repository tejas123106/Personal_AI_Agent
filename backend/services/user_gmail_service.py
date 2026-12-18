
import re

from backend.tools.user_gmail_tool import (
    get_gmail_profile,
    get_user_latest_emails,
    get_user_unread_emails,
    get_user_important_emails,
    search_user_emails
)


def format_emails(emails: list):

    if not emails:
        return "No matching emails found."

    response = [
        f"Found {len(emails)} email(s):\n"
    ]

    for index, email in enumerate(emails, 1):

        status = (
            "Unread"
            if email["unread"]
            else "Read"
        )

        response.append(
            f"{index}. {email['subject']}\n"
            f"From: {email['sender']}\n"
            f"Date: {email['date']}\n"
            f"Status: {status}\n"
        )

    return "\n".join(response)


def process_gmail_request(
    telegram_user_id: int,
    message: str
):

    message = re.sub(
        r"^/gmail(?:@\w+)?\s*",
        "",
        message.strip(),
        flags=re.IGNORECASE
    )

    text = message.lower()

    count_match = re.search(
        r"\b(\d+)\s+(?:unread\s+|latest\s+|important\s+)?emails?\b",
        text
    )

    count = (
        int(count_match.group(1))
        if count_match
        else 5
    )

    count = max(1, min(count, 20))

    if re.search(
        r"\b(send|delete|reply|forward|draft|archive|modify)\b",
        text
    ):

        return (
            "Gmail is currently in read-only mode. "
            "Email modification is not supported."
        )

    if text == "profile":

        profile = get_gmail_profile(
            telegram_user_id
        )

        return (
            "Gmail Profile\n\n"
            f"Email: {profile['email']}\n"
            f"Total messages: {profile['messages_total']}\n"
            f"Total threads: {profile['threads_total']}"
        )

    if text.startswith("search "):

        query = message[7:].strip()

        emails = search_user_emails(
            telegram_user_id,
            query=query,
            max_results=count
        )

    elif "unread" in text:

        emails = get_user_unread_emails(
            telegram_user_id,
            count
        )

    elif "important" in text:

        emails = get_user_important_emails(
            telegram_user_id,
            count
        )

    elif "today" in text:

        emails = search_user_emails(
            telegram_user_id,
            query="in:inbox newer_than:1d",
            max_results=count
        )

    elif "week" in text:

        emails = search_user_emails(
            telegram_user_id,
            query="in:inbox newer_than:7d",
            max_results=count
        )

    elif not text or re.fullmatch(
        r"(?:show\s+(?:me\s+)?)?(?:my\s+)?"
        r"(?:latest\s+)?(?:\d+\s+)?"
        r"(?:latest\s+)?emails?",
        text
    ):

        emails = get_user_latest_emails(
            telegram_user_id,
            count
        )

    else:

        return (
            "Supported Gmail requests:\n\n"
            "/gmail latest emails\n"
            "/gmail unread emails\n"
            "/gmail important emails\n"
            "/gmail emails today\n"
            "/gmail search <query>\n"
            "/gmail profile"
        )

    return format_emails(emails)
