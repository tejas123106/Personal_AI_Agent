
from backend.services.google_api_service import (
    get_user_gmail_service
)


def get_gmail_profile(telegram_user_id: int):

    service = get_user_gmail_service(
        telegram_user_id
    )

    profile = service.users().getProfile(
        userId="me"
    ).execute()

    return {
        "email": profile.get("emailAddress"),
        "messages_total": profile.get("messagesTotal"),
        "threads_total": profile.get("threadsTotal")
    }


def search_user_emails(
    telegram_user_id: int,
    query: str = "",
    max_results: int = 5
):

    service = get_user_gmail_service(
        telegram_user_id
    )

    max_results = max(
        1,
        min(max_results, 20)
    )

    response = service.users().messages().list(
        userId="me",
        q=query,
        maxResults=max_results
    ).execute()

    messages = response.get("messages", [])

    emails = []

    for message in messages:

        details = service.users().messages().get(
            userId="me",
            id=message["id"],
            format="metadata",
            metadataHeaders=[
                "From",
                "Subject",
                "Date"
            ]
        ).execute()

        headers = {
            header["name"].lower(): header["value"]
            for header in details.get(
                "payload", {}
            ).get("headers", [])
        }

        emails.append({
            "id": message["id"],
            "sender": headers.get("from", "Unknown"),
            "subject": headers.get(
                "subject", "No subject"
            ),
            "date": headers.get("date", ""),
            "unread": (
                "UNREAD" in details.get("labelIds", [])
            )
        })

    return emails


def get_user_latest_emails(
    telegram_user_id: int,
    max_results: int = 5
):

    return search_user_emails(
        telegram_user_id,
        query="in:inbox",
        max_results=max_results
    )


def get_user_unread_emails(
    telegram_user_id: int,
    max_results: int = 5
):

    return search_user_emails(
        telegram_user_id,
        query="in:inbox is:unread",
        max_results=max_results
    )


def get_user_important_emails(
    telegram_user_id: int,
    max_results: int = 5
):

    return search_user_emails(
        telegram_user_id,
        query="in:inbox is:important",
        max_results=max_results
    )
