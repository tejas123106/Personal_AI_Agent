
from backend.services.google_intent_service import (
    detect_google_intent,
    normalize_gmail_request,
    normalize_calendar_request
)


def main():

    test_cases = [
        ("Show my unread emails", "gmail"),
        ("Show my latest 10 emails", "gmail"),
        ("Find emails related to internships", "gmail"),
        ("What meetings do I have tomorrow?", "calendar"),
        ("Am I free today?", "calendar"),
        ("What is my schedule this week?", "calendar"),
        ("Show my emails and calendar", "multiple_google"),
        ("What is machine learning?", None),
        ("What is Gmail?", None),
        ("Explain Google Calendar", None),
        ("What are the latest AI updates?", None)
    ]

    for message, expected in test_cases:

        result = detect_google_intent(message)

        assert result == expected, (
            f"Expected {expected}, got {result}"
        )

        print(f"PASSED: {message} -> {result}")

    assert normalize_gmail_request(
        "Show my latest 10 emails"
    ) == "/gmail 10 latest emails"

    assert normalize_gmail_request(
        "Show my unread emails"
    ) == "/gmail 5 unread emails"

    assert normalize_calendar_request(
        "What meetings do I have tomorrow?"
    ) == "/calendar tomorrow"

    assert normalize_calendar_request(
        "Am I free today?"
    ) == "/calendar free today"

    print("\nAll Google intent tests passed!")


if __name__ == "__main__":
    main()
