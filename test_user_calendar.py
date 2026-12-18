
from backend.config import config

from backend.services.google_account_service import (
    get_google_account
)

from backend.tools.user_calendar_tool import (
    get_user_today_events,
    get_user_tomorrow_events,
    get_user_week_events,
    get_user_month_events,
    get_user_upcoming_events
)

from backend.services.user_calendar_service import (
    find_user_free_slots
)


def main():

    user_id = int(
        config.TELEGRAM_ALLOWED_USER_ID
    )

    account = get_google_account(user_id)

    assert account is not None, (
        "Connect your Google account first."
    )

    print("Testing individual Calendar access...\n")

    today = get_user_today_events(user_id)

    print("Today's events:", len(today))

    tomorrow = get_user_tomorrow_events(user_id)

    print("Tomorrow's events:", len(tomorrow))

    week = get_user_week_events(user_id)

    print("This week's events:", len(week))

    month = get_user_month_events(user_id)

    print("This month's events:", len(month))

    upcoming = get_user_upcoming_events(
        user_id,
        days=7
    )

    print("Upcoming events:", len(upcoming))

    slots = find_user_free_slots(
        user_id,
        day_offset=1
    )

    print("Tomorrow's free slots:", len(slots))

    print("\nIndividual Calendar test completed!")


if __name__ == "__main__":

    main()
