
import httpx

from backend.config import config


def get_headers():

    return {
        "X-API-Key": config.BACKEND_API_KEY
    }


def require_private_mode():

    if config.PUBLIC_MODE:

        raise PermissionError(
            "Legacy assistant services are disabled "
            "in public mode."
        )


# Send user messages to FastAPI

async def ask_assistant(message, thread_id):

    require_private_mode()

    async with httpx.AsyncClient(
        timeout=600.0
    ) as client:

        response = await client.post(
            f"{config.BACKEND_API_URL}/chat",
            json={
                "message": message,
                "thread_id": thread_id
            },
            headers=get_headers()
        )

        response.raise_for_status()

        return response.json()


# Upload documents to the local RAG system

async def upload_document(
    filename, content, thread_id
):

    require_private_mode()

    async with httpx.AsyncClient(
        timeout=600.0
    ) as client:

        response = await client.post(
            f"{config.BACKEND_API_URL}/upload",
            files={
                "file": (
                    filename,
                    content,
                    "application/octet-stream"
                )
            },
            data={
                "thread_id": thread_id
            },
            headers=get_headers()
        )

        response.raise_for_status()

        return response.json()
