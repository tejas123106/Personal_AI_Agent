
from backend.services.rate_limit_service import (
    consume_global_llm_usage
)

from backend.services.privacy_service import (
    require_external_ai_consent
)


def invoke_controlled_llm(
    llm,
    messages,
    telegram_user_id: int,
    external: bool = False
):

    if external:

        require_external_ai_consent(
            telegram_user_id
        )

        consume_global_llm_usage()

        require_external_ai_consent(
            telegram_user_id
        )

    return llm.invoke(messages)
