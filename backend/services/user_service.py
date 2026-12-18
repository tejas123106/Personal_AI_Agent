
from sqlalchemy import select, func
from sqlalchemy.dialects.postgresql import insert

from backend.database.cloud_connection import (
    CloudSessionLocal
)

from backend.database.cloud_models import User


def register_user(
    telegram_user_id: int,
    username: str = None,
    first_name: str = None,
    last_name: str = None,
    language_code: str = "en"
):

    with CloudSessionLocal.begin() as db:

        statement = insert(User).values(
            telegram_user_id=telegram_user_id,
            username=username,
            first_name=first_name,
            last_name=last_name,
            language_code=language_code or "en",
            is_active=True
        )

        statement = statement.on_conflict_do_update(
            index_elements=["telegram_user_id"],
            set_={
                "username": statement.excluded.username,
                "first_name": statement.excluded.first_name,
                "last_name": statement.excluded.last_name,
                "language_code": statement.excluded.language_code,
                "updated_at": func.now()
            }
        ).returning(User.id)

        user_id = db.execute(
            statement
        ).scalar_one()

        user = db.get(User, user_id)

        return {
            "id": user.id,
            "telegram_user_id": user.telegram_user_id,
            "username": user.username,
            "first_name": user.first_name,
            "is_active": user.is_active
        }


def get_user(telegram_user_id: int):

    with CloudSessionLocal() as db:

        user = db.execute(
            select(User).where(
                User.telegram_user_id == telegram_user_id
            )
        ).scalar_one_or_none()

        if user is None:
            return None

        return {
            "id": user.id,
            "telegram_user_id": user.telegram_user_id,
            "username": user.username,
            "first_name": user.first_name,
            "is_active": user.is_active
        }


def count_users():

    with CloudSessionLocal() as db:

        return db.execute(
            select(func.count()).select_from(User)
        ).scalar_one()
