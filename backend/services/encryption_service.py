
import json

from cryptography.fernet import Fernet, InvalidToken
from backend.config import config


def get_cipher():

    key = config.TOKEN_ENCRYPTION_KEY

    if not key:
        raise ValueError(
            "TOKEN_ENCRYPTION_KEY is not configured."
        )

    return Fernet(key.encode("utf-8"))


def encrypt_text(value: str) -> str:

    cipher = get_cipher()

    encrypted = cipher.encrypt(
        value.encode("utf-8")
    )

    return encrypted.decode("utf-8")


def decrypt_text(encrypted_value: str) -> str:

    cipher = get_cipher()

    try:

        decrypted = cipher.decrypt(
            encrypted_value.encode("utf-8")
        )

        return decrypted.decode("utf-8")

    except InvalidToken:

        raise ValueError(
            "Unable to decrypt the stored data."
        ) from None


def encrypt_tokens(tokens: dict) -> str:

    serialized_tokens = json.dumps(tokens)

    return encrypt_text(serialized_tokens)


def decrypt_tokens(encrypted_tokens: str) -> dict:

    decrypted_data = decrypt_text(
        encrypted_tokens
    )

    tokens = json.loads(decrypted_data)

    if not isinstance(tokens, dict):
        raise ValueError("Invalid token data.")

    return tokens
