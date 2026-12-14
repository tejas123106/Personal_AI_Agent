
import base64

from bs4 import BeautifulSoup

from backend.integrations.gmail_auth import (
    get_gmail_service
)


def extract_body(payload):

    mime_type = payload.get("mimeType", "")
    body = payload.get("body", {})
    data = body.get("data")

    if data and mime_type in (
        "text/plain", "text/html"
    ):

        data += "=" * (-len(data) % 4)

        text = base64.urlsafe_b64decode(
            data
        ).decode("utf-8", errors="replace")

        if mime_type == "text/html":

            text = BeautifulSoup(
                text, "html.parser"
            ).get_text(separator=" ", strip=True)

        return text

    parts = payload.get("parts", [])

    # Prefer plain text
    for part in parts:

        if part.get("mimeType") == "text/plain":

            text = extract_body(part)

            if text:
                return text

    for part in parts:

        if part.get("filename"):
            continue

        text = extract_body(part)

        if text:
            return text

    return ""


def get_email(service, message_id):

    message = service.users().messages().get(
        userId="me",
        id=message_id,
        format="full"
    ).execute()

    payload = message.get("payload", {})

    headers = {
        item["name"].lower(): item["value"]
        for item in payload.get("headers", [])
    }

    body = extract_body(payload)

    return {
        "id": message["id"],
        "thread_id": message["threadId"],
        "sender": headers.get("from", "Unknown"),
        "subject": headers.get("subject", "No Subject"),
        "date": headers.get("date", ""),
        "snippet": message.get("snippet", ""),
        "body": body or message.get("snippet", ""),
        "unread": "UNREAD" in message.get("labelIds", [])
    }


def search_emails(query="", max_results=5):

    service = get_gmail_service()

    max_results = max(1, min(max_results, 20))

    response = service.users().messages().list(
        userId="me",
        q=query,
        maxResults=max_results
    ).execute()

    messages = response.get("messages", [])

    emails = []

    for message in messages:

        email = get_email(
            service,
            message["id"]
        )

        emails.append(email)

    return emails


def get_latest_emails(max_results=5):

    return search_emails(
        query="in:inbox",
        max_results=max_results
    )


def get_unread_emails(max_results=5):

    return search_emails(
        query="in:inbox is:unread",
        max_results=max_results
    )


def get_important_emails(max_results=5):

    return search_emails(
        query="in:inbox is:important",
        max_results=max_results
    )
