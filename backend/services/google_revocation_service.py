
import requests

GOOGLE_REVOKE_URL = "https://oauth2.googleapis.com/revoke"


def revoke_google_token(token: str) -> bool:

    if not token:
        return False

    try:

        response = requests.post(
            GOOGLE_REVOKE_URL,
            data={"token": token},
            headers={
                "Content-Type":
                "application/x-www-form-urlencoded"
            },
            timeout=20,
            allow_redirects=False
        )

        return response.status_code == 200

    except requests.RequestException:

        return False
