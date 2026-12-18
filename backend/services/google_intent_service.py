
import re


def detect_google_intent(message: str):

    text = message.strip().lower()

    if not text:
        return None

    # Preserve explicit commands for their own handlers
    if text.startswith("/"):
        return None

    gmail_pattern = (
        r"\b(email|emails|gmail|inbox|"
        r"mailbox|unread mail)\b"
    )

    calendar_pattern = (
        r"\b(calendar|schedule|meeting|meetings|"
        r"appointment|appointments|events)\b"
    )

    availability_pattern = (
        r"\b(am i free|when am i free|"
        r"free time|free slots|"
        r"am i available|my availability)\b"
    )

    personal_pattern = (
        r"\b(my|me|i|inbox)\b"
    )

    gmail_match = bool(
        re.search(gmail_pattern, text)
    )

    calendar_match = bool(
        re.search(calendar_pattern, text)
        or re.search(availability_pattern, text)
    )

    personal_match = bool(
        re.search(personal_pattern, text)
    )

    action_match = bool(
        re.match(
            r"^(please\s+)?"
            r"(show|check|find|list|get|read|"
            r"search|summarize|summarise)\b",
            text
        )
    )

    if not personal_match and not action_match:
        return None

    if gmail_match and calendar_match:
        return "multiple_google"

    if gmail_match:
        return "gmail"

    if calendar_match:
        return "calendar"

    return None


def normalize_gmail_request(message: str):

    text = message.strip()
    lower = text.lower()

    if re.search(
        r"\b(send|delete|reply|forward|draft|"
        r"archive|modify|summarize|summarise)\b",
        lower
    ):
        return "/gmail " + text

    count_match = re.search(
        r"\b(\d{1,3})\b",
        lower
    )

    count = (
        int(count_match.group(1))
        if count_match
        else 5
    )

    count = max(1, min(count, 20))

    related = re.search(
        r"(?:related to|about)\s+(.+)",
        text,
        re.IGNORECASE
    )

    if related:

        keyword = related.group(1).strip(" ?.")

        return f"/gmail search {keyword}"

    sender = re.search(
        r"\bfrom\s+(.+)",
        text,
        re.IGNORECASE
    )

    if sender:

        name = sender.group(1).strip(" ?.")

        return f"/gmail search from:({name})"

    if "unread" in lower:
        return f"/gmail {count} unread emails"

    if "important" in lower:
        return f"/gmail {count} important emails"

    if "today" in lower:
        return "/gmail emails today"

    if "week" in lower:
        return "/gmail emails this week"

    if "latest" in lower or "recent" in lower:
        return f"/gmail {count} latest emails"

    if re.search(
        r"\b(show|list|get|check|read)\b",
        lower
    ):
        return f"/gmail {count} latest emails"

    return "/gmail " + text


def normalize_calendar_request(message: str):

    text = message.strip()
    lower = text.lower()

    if re.search(
        r"\b(create|add|delete|cancel|reschedule|"
        r"modify|update|book|remove)\b",
        lower
    ):
        return "/calendar " + text

    if re.search(
        r"\b(free|available|availability)\b",
        lower
    ):

        if "tomorrow" in lower:
            return "/calendar free tomorrow"

        if "today" in lower:
            return "/calendar free today"

        return "/calendar " + text

    if "tomorrow" in lower:
        return "/calendar tomorrow"

    if "today" in lower:
        return "/calendar today"

    if "this week" in lower:
        return "/calendar this week"

    if "this month" in lower:
        return "/calendar this month"

    days = re.search(
        r"\bnext\s+(\d+)\s+days?\b",
        lower
    )

    if days:
        return f"/calendar next {days.group(1)} days"

    if "upcoming" in lower:
        return "/calendar upcoming"

    search = re.search(
        r"\b(?:find|search for)\s+(?:my\s+)?(.+)",
        text,
        re.IGNORECASE
    )

    if search:

        keyword = search.group(1).strip(" ?.")

        return f"/calendar search {keyword}"

    return "/calendar " + text
