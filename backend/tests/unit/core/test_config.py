import pytest


def test_settings_loads_with_env(monkeypatch):
    monkeypatch.setenv("MONGODB_URI", "mongodb://localhost:27017/test")
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/0")
    monkeypatch.setenv("LITELLM_API_KEY", "sk-test")
    monkeypatch.setenv("ADMIN_API_KEY", "admin-test")

    # Clear cache so fresh Settings is created
    from app.core import config as cfg_module
    cfg_module.get_settings.cache_clear()

    from app.core.config import Settings
    s = Settings()
    assert s.mongodb_uri == "mongodb://localhost:27017/test"
    assert s.llm.model == "gpt-4.1"
    assert s.app.api_v1_prefix == "/v1"


def test_settings_env_overrides_yaml(monkeypatch):
    monkeypatch.setenv("MONGODB_URI", "mongodb://localhost:27017/test")
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/0")
    monkeypatch.setenv("LITELLM_API_KEY", "sk-test")
    monkeypatch.setenv("ADMIN_API_KEY", "admin-test")
    monkeypatch.setenv("LLM__MODEL", "gpt-4o")

    from app.core import config as cfg_module
    cfg_module.get_settings.cache_clear()

    from app.core.config import Settings
    s = Settings()
    assert s.llm.model == "gpt-4o"
