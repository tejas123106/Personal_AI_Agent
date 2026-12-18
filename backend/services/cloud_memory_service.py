
from sqlalchemy import select, delete, func

from backend.config import config

from backend.database.cloud_connection import (
    CloudSessionLocal
)

from backend.database.cloud_models import (
    User,
    UserMemory
)

from backend.services.cloud_embedding_service import (
    generate_embedding
)

from backend.services.cloud_conversation_service import (
    get_active_user
)


MAX_MEMORY_CHARS = 2000


def save_memory(
    telegram_user_id: int,
    content: str,
    category: str = "general"
):

    content = content.strip()

    if not content:
        raise ValueError("Memory cannot be empty.")

    if len(content) > MAX_MEMORY_CHARS:
        raise ValueError("Memory is too long.")

    embedding = generate_embedding(content)

    with CloudSessionLocal.begin() as db:

        user = get_active_user(
            db, telegram_user_id
        )

        existing = db.execute(
            select(UserMemory)
            .where(
                UserMemory.user_id == user.id,
                UserMemory.content == content
            )
            .limit(1)
        ).scalar_one_or_none()

        if existing is not None:

            return {
                "memory_id": existing.id,
                "status": "already_exists"
            }

        count = db.execute(
            select(func.count())
            .select_from(UserMemory)
            .where(
                UserMemory.user_id == user.id
            )
        ).scalar_one()

        if count >= config.MEMORY_MAX_ITEMS:

            raise ValueError(
                "Memory storage limit reached."
            )

        memory = UserMemory(
            user_id=user.id,
            content=content,
            category=category,
            embedding=embedding,
            embedding_model=config.CLOUD_EMBEDDING_MODEL,
            source="explicit"
        )

        db.add(memory)
        db.flush()

        return {
            "memory_id": memory.id,
            "status": "saved"
        }


def list_memories(
    telegram_user_id: int,
    limit: int = 20,
    offset: int = 0
):

    limit = max(1, min(limit, 50))
    offset = max(0, offset)

    with CloudSessionLocal() as db:

        memories = db.execute(
            select(UserMemory)
            .join(
                User,
                UserMemory.user_id == User.id
            )
            .where(
                User.telegram_user_id
                == telegram_user_id,
                User.is_active.is_(True)
            )
            .order_by(UserMemory.id.desc())
            .limit(limit)
            .offset(offset)
        ).scalars().all()

        return [
            {
                "memory_id": memory.id,
                "content": memory.content,
                "category": memory.category
            }
            for memory in memories
        ]


def search_memories(
    telegram_user_id: int,
    query: str,
    top_k: int | None = None
):

    if not query.strip():
        return []

    if top_k is None:
        top_k = config.MEMORY_TOP_K

    top_k = max(1, min(top_k, 10))

    embedding = generate_embedding(query)

    distance = UserMemory.embedding.cosine_distance(
        embedding
    )

    similarity = (1 - distance).label("similarity")

    with CloudSessionLocal() as db:

        results = db.execute(
            select(UserMemory, similarity)
            .join(
                User,
                UserMemory.user_id == User.id
            )
            .where(
                User.telegram_user_id
                == telegram_user_id,
                User.is_active.is_(True),
                UserMemory.embedding_model
                == config.CLOUD_EMBEDDING_MODEL
            )
            .order_by(distance)
            .limit(top_k)
        ).all()

        return [
            {
                "memory_id": memory.id,
                "content": memory.content,
                "category": memory.category,
                "similarity": round(float(score), 4)
            }
            for memory, score in results
            if score is not None
            and score >= config.MEMORY_MIN_SIMILARITY
        ]


def delete_memory(
    telegram_user_id: int,
    memory_id: int
):

    with CloudSessionLocal.begin() as db:

        user = get_active_user(
            db, telegram_user_id
        )

        result = db.execute(
            delete(UserMemory)
            .where(
                UserMemory.user_id == user.id,
                UserMemory.id == memory_id
            )
        )

        return result.rowcount > 0


def delete_all_memories(
    telegram_user_id: int
):

    with CloudSessionLocal.begin() as db:

        user = get_active_user(
            db, telegram_user_id
        )

        result = db.execute(
            delete(UserMemory)
            .where(
                UserMemory.user_id == user.id
            )
        )

        return result.rowcount
