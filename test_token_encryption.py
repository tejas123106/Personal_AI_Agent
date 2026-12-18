
from backend.services.encryption_service import (
    encrypt_text,
    decrypt_text,
    encrypt_tokens,
    decrypt_tokens
)


def test_encryption():

    print("Testing token encryption...\n")

    sample_tokens = {
        "access_token": "sample_access_token",
        "refresh_token": "sample_refresh_token",
        "token_type": "Bearer",
        "expires_in": 3600
    }

    encrypted = encrypt_tokens(sample_tokens)

    assert isinstance(encrypted, str)

    assert sample_tokens["access_token"] not in encrypted
    assert sample_tokens["refresh_token"] not in encrypted

    print("Token encryption: PASSED")

    decrypted = decrypt_tokens(encrypted)

    assert decrypted == sample_tokens

    print("Token decryption: PASSED")

    text = "Personal AI Agent"

    encrypted_text = encrypt_text(text)

    assert decrypt_text(encrypted_text) == text

    print("Text encryption: PASSED")

    try:

        decrypt_text("invalid_encrypted_token")

    except ValueError:

        print("Invalid token handling: PASSED")

    else:

        raise AssertionError(
            "Invalid token was accepted."
        )

    print("\nAll encryption tests passed!")


if __name__ == "__main__":

    test_encryption()
