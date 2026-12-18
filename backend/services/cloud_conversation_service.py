
from uuid import uuid4

from sqlalchemy import select, delete, func

from backend.config import config

from backend.database.cloud_connection import (
    CloudSessionLocal
)

from backend.database.cloud_models import (
    User,
    Conversation,
    ConversationMessage
)


MAX_HISTORY_MESSAGES = 100
MAX_MESSAGE_CHARS = 16000


def get_active_user(db, telegram_user_id):

    user = db.execute(
        select(User)
        .where(
            User.telegram_user_id == telegram_user_id,
            User.is_active.is_(True)
        )
        .with_for_update()
    ).scalar_one_or_none()

    if user is None:
        raise PermissionError(
            "Active user account not found."
        )

    return user


def get_or_create_conversation(db, user_id):

    conversation = db.execute(
        select(Conversation)
        .where(
            Conversation.user_id == user_id,
            Conversation.is_active.is_(True)
        )
        .order_by(Conversation.id.desc())
        .limit(1)
    ).scalar_one_or_none()

    if conversation is None:

        conversation = Conversation(
            user_id=user_id,
            session_id=uuid4().hex,
            title="Telegram conversation",
            is_active=True
        )

        db.add(conversation)
        db.flush()

    return conversation


def get_conversation_history(
    telegram_user_id: int,
    limit: int | None = None
):

    if limit is None:
        limit = config.MEMORY_HISTORY_LIMIT

    limit = max(1, min(limit, 50))

    with CloudSessionLocal.begin() as db:

        user = get_active_user(
            db, telegram_user_id
        )

        conversation = get_or_create_conversation(
            db, user.id
        )

        messages = db.execute(
            select(ConversationMessage)
            .where(
                ConversationMessage.conversation_id
                == conversation.id
            )
            .order_by(
                ConversationMessage.id.desc()
            )
            .limit(limit)
        ).scalars().all()

        return {
            "session_id": conversation.session_id,
            "messages": [
                {
                    "role": message.role,
                    "content": message.content
                }
                for message in reversed(messages)
            ]
        }


def save_conversation_turn(
    telegram_user_id: int,
    session_id: str,
    user_message: str,
    assistant_message: str,
    agent_name: str = "chat"
):

    if not user_message.strip():
        raise ValueError("Empty user message.")

    if not assistant_message.strip():
        raise ValueError("Empty assistant message.")

    if (
        len(user_message) > MAX_MESSAGE_CHARS
        or len(assistant_message) > MAX_MESSAGE_CHARS
    ):
        raise ValueError("Message is too long.")

    with CloudSessionLocal.begin() as db:

        user = get_active_user(
            db, telegram_user_id
        )

        conversation = db.execute(
            select(Conversation)
            .where(
                Conversation.user_id == user.id,
                Conversation.session_id == session_id,
                Conversation.is_active.is_(True)
            )
        ).scalar_one_or_none()

        if conversation is None:
            raise RuntimeError(
                "Conversation has changed."
            )

        db.add_all([
            ConversationMessage(
                conversation_id=conversation.id,
                role="user",
                content=user_message
            ),
            ConversationMessage(
                conversation_id=conversation.id,
                role="assistant",
                content=assistant_message,
                agent_name=agent_name
            )
        ])

        conversation.updated_at = func.now()

        db.flush()

        old_message_ids = db.execute(
            select(ConversationMessage.id)
            .where(
                ConversationMessage.conversation_id
                == conversation.id
            )
            .order_by(
                ConversationMessage.id.desc()
            )
            .offset(MAX_HISTORY_MESSAGES)
        ).scalars().all()

        if old_message_ids:

            db.execute(
                delete(ConversationMessage)
                .where(
                    ConversationMessage.conversation_id
                    == conversation.id,
                    ConversationMessage.id.in_(
                        old_message_ids
                    )
                )
            )

        return True


def reset_conversation(telegram_user_id: int):

    with CloudSessionLocal.begin() as db:

        user = get_active_user(
            db, telegram_user_id
        )

        db.execute(
            delete(Conversation)
            .where(
                Conversation.user_id == user.id
            )
        )

        conversation = get_or_create_conversation(
            db, user.id
        )

        return {
            "status": "success",
            "session_id": conversation.session_id
        }


def count_conversation_messages(
    telegram_user_id: int
):

    with CloudSessionLocal() as db:

        return db.execute(
            select(func.count())
            .select_from(ConversationMessage)
            .join(
                Conversation,
                ConversationMessage.conversation_id
                == Conversation.id
            )
            .join(
                User,
                Conversation.user_id == User.id
            )
            .where(
                User.telegram_user_id == telegram_user_id,
                User.is_active.is_(True)
            )
        ).scalar_one()
