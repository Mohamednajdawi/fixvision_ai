import pytest
from app.core.security import generate_api_key, hash_api_key, verify_api_key


def test_hash_is_deterministic():
    key = "test-api-key-123"
    assert hash_api_key(key) == hash_api_key(key)


def test_hash_is_64_hex_chars():
    assert len(hash_api_key("any-key")) == 64


def test_verify_correct_key():
    key = "test-api-key-123"
    assert verify_api_key(key, hash_api_key(key)) is True


def test_verify_wrong_key():
    assert verify_api_key("wrong", hash_api_key("correct")) is False


def test_generate_api_key_format():
    key = generate_api_key()
    assert key.startswith("fv_")
    assert len(key) > 20


def test_generate_api_key_unique():
    keys = {generate_api_key() for _ in range(50)}
    assert len(keys) == 50
