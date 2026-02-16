from app.core.security import create_access_token, decode_token, hash_password, verify_password


def test_password_hashing() -> None:
    password = "StrongPassword123!"
    hashed = hash_password(password)

    assert verify_password(password, hashed) is True
    assert verify_password("wrong", hashed) is False


def test_access_token_roundtrip() -> None:
    token = create_access_token("user-id")
    payload = decode_token(token, token_type="access")

    assert payload["sub"] == "user-id"
    assert payload["type"] == "access"
