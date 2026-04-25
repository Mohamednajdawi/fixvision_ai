import pytest


def test_app_creates_successfully(monkeypatch):
    monkeypatch.setenv("MONGODB_URI", "mongodb://localhost:27017/test")
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/0")
    monkeypatch.setenv("LITELLM_API_KEY", "sk-test")
    monkeypatch.setenv("ADMIN_API_KEY", "admin-test")

    from app.core.config import get_settings
    get_settings.cache_clear()

    from app.main import create_app
    app = create_app()
    assert app.title == "FixVision AI"


def test_all_routes_registered(monkeypatch):
    monkeypatch.setenv("MONGODB_URI", "mongodb://localhost:27017/test")
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/0")
    monkeypatch.setenv("LITELLM_API_KEY", "sk-test")
    monkeypatch.setenv("ADMIN_API_KEY", "admin-test")

    from app.core.config import get_settings
    get_settings.cache_clear()

    from app.main import create_app
    app = create_app()
    paths = {r.path for r in app.routes}

    assert "/v1/experiments" in paths
    assert "/v1/keys" in paths
    assert "/v1/tasks/{task_id}" in paths
    assert "/health" in paths
