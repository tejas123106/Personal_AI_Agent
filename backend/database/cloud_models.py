from sqlalchemy import ForeignKey, Text
from sqlalchemy import Integer, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    Column,
    BigInteger,
    String,
    Boolean,
    DateTime,
    func
)
from sqlalchemy import Date

from sqlalchemy import (
    Integer,
    UniqueConstraint,
    CheckConstraint
)

from pgvector.sqlalchemy import Vector
from backend.database.cloud_connection import CloudBase


class User(CloudBase):

    __tablename__ = "users"

    id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    telegram_user_id = Column(
        BigInteger,
        unique=True,
        nullable=False,
        index=True
    )

    username = Column(
        String(255),
        nullable=True
    )

    first_name = Column(
        String(255),
        nullable=True
    )

    last_name = Column(
        String(255),
        nullable=True
    )

    language_code = Column(
        String(20),
        default="en"
    )

    is_active = Column(
        Boolean,
        nullable=False,
        default=True
    )

    google_auth_generation = Column(
        BigInteger,
        nullable=False,
        default=0,
        server_default="0"
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )


class GoogleAccount(CloudBase):

    __tablename__ = "google_accounts"

    id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    user_id = Column(
        BigInteger,
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False
    )

    google_email = Column(
        String(255),
        nullable=False
    )

    google_subject = Column(
        String(255),
        nullable=False
    )

    encrypted_tokens = Column(
        Text,
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )


class OAuthSession(CloudBase):

    __tablename__ = "oauth_sessions"

    id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    user_id = Column(
        BigInteger,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    google_auth_generation = Column(
        BigInteger,
        nullable=False,
        default=0,
        server_default="0"
    )

    state_hash = Column(
        String(64),
        unique=True,
        nullable=False
    )

    encrypted_verifier = Column(
        Text,
        nullable=False
    )

    expires_at = Column(
        DateTime(timezone=True),
        nullable=False,
        index=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )


class PendingGoogleConnection(CloudBase):

    __tablename__ = "pending_google_connections"

    id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    user_id = Column(
        BigInteger,
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False
    )

    google_auth_generation = Column(
        BigInteger,
        nullable=False,
        default=0,
        server_default="0"
    )
    google_email = Column(
        String(255),
        nullable=False
    )

    google_subject = Column(
        String(255),
        nullable=False
    )

    encrypted_tokens = Column(
        Text,
        nullable=False
    )

    confirmation_hash = Column(
        String(64),
        nullable=False
    )

    expires_at = Column(
        DateTime(timezone=True),
        nullable=False,
        index=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )


class Document(CloudBase):

    __tablename__ = "documents"

    id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    user_id = Column(
        BigInteger,
        ForeignKey(
            "users.id",
            ondelete="CASCADE"
        ),
        nullable=False,
        index=True
    )

    filename = Column(
        String(255),
        nullable=False
    )

    file_type = Column(
        String(20),
        nullable=False
    )

    file_size = Column(
        BigInteger,
        nullable=False
    )

    storage_path = Column(
        Text,
        nullable=True,
        unique=True
    )

    status = Column(
        String(30),
        nullable=False,
        default="pending"
    )

    total_chunks = Column(
        Integer,
        nullable=False,
        default=0
    )

    embedding_model = Column(
        String(255),
        nullable=False,
        default="sentence-transformers/all-MiniLM-L6-v2"
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )


class DocumentChunk(CloudBase):

    __tablename__ = "document_chunks"

    __table_args__ = (
        UniqueConstraint(
            "document_id",
            "chunk_index",
            name="uq_document_chunk_index"
        ),
    )

    id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    document_id = Column(
        BigInteger,
        ForeignKey(
            "documents.id",
            ondelete="CASCADE"
        ),
        nullable=False,
        index=True
    )

    chunk_index = Column(
        Integer,
        nullable=False
    )

    content = Column(
        Text,
        nullable=False
    )

    embedding = Column(
        Vector(384),
        nullable=False
    )

    chunk_metadata = Column(
        JSONB,
        nullable=False,
        default=dict
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )


class Conversation(CloudBase):

    __tablename__ = "conversations"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "session_id",
            name="uq_user_conversation_session"
        ),
    )

    id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    user_id = Column(
        BigInteger,
        ForeignKey(
            "users.id",
            ondelete="CASCADE"
        ),
        nullable=False,
        index=True
    )

    session_id = Column(
        String(100),
        nullable=False
    )

    title = Column(
        String(255),
        nullable=True
    )

    summary = Column(
        Text,
        nullable=True
    )

    summarized_message_count = Column(
        Integer,
        nullable=False,
        default=0
    )

    is_active = Column(
        Boolean,
        nullable=False,
        default=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )


class ConversationMessage(CloudBase):

    __tablename__ = "conversation_messages"

    __table_args__ = (
        CheckConstraint(
            "role IN ('user', 'assistant')",
            name="ck_conversation_message_role"
        ),
    )

    id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    conversation_id = Column(
        BigInteger,
        ForeignKey(
            "conversations.id",
            ondelete="CASCADE"
        ),
        nullable=False,
        index=True
    )

    role = Column(
        String(20),
        nullable=False
    )

    content = Column(
        Text,
        nullable=False
    )

    agent_name = Column(
        String(50),
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )


class UserMemory(CloudBase):

    __tablename__ = "user_memories"

    id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    user_id = Column(
        BigInteger,
        ForeignKey(
            "users.id",
            ondelete="CASCADE"
        ),
        nullable=False,
        index=True
    )

    content = Column(
        Text,
        nullable=False
    )

    category = Column(
        String(50),
        nullable=False,
        default="general"
    )

    embedding = Column(
        Vector(384),
        nullable=False
    )

    embedding_model = Column(
        String(255),
        nullable=False,
        default="sentence-transformers/all-MiniLM-L6-v2"
    )

    source = Column(
        String(50),
        nullable=False,
        default="explicit"
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )



class UserConsent(CloudBase):

    __tablename__ = "user_consents"

    id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    user_id = Column(
        BigInteger,
        ForeignKey(
            "users.id",
            ondelete="CASCADE"
        ),
        nullable=False,
        unique=True
    )

    policy_version = Column(
        String(20),
        nullable=False
    )

    external_ai_allowed = Column(
        Boolean,
        nullable=False,
        default=False
    )

    accepted_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )



class UserUsage(CloudBase):

    __tablename__ = "user_usage"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "usage_date",
            "feature",
            name="uq_user_daily_feature"
        ),
    )

    id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    user_id = Column(
        BigInteger,
        ForeignKey(
            "users.id",
            ondelete="CASCADE"
        ),
        nullable=False,
        index=True
    )

    usage_date = Column(
        Date,
        nullable=False
    )

    feature = Column(
        String(50),
        nullable=False
    )

    request_count = Column(
        Integer,
        nullable=False,
        default=0
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )


class GlobalUsage(CloudBase):

    __tablename__ = "global_usage"

    usage_date = Column(
        Date,
        primary_key=True
    )

    feature = Column(
        String(50),
        primary_key=True
    )

    request_count = Column(
        Integer,
        nullable=False,
        default=0
    )
