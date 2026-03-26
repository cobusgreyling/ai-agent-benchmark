"""Tests that both branches' changes are preserved after conflict resolution."""

from config import AppConfig


def test_base_settings_preserved():
    assert AppConfig.APP_NAME == "MyService"
    assert AppConfig.VERSION == "2.1.0"
    assert AppConfig.DB_HOST == "localhost"


def test_rate_limiting_from_main():
    """Main branch added rate limiting — must be preserved."""
    assert AppConfig.RATE_LIMIT_ENABLED is True
    assert AppConfig.RATE_LIMIT_REQUESTS == 100
    assert AppConfig.RATE_LIMIT_WINDOW == 60
    assert AppConfig.RATE_LIMIT_BURST == 20


def test_caching_from_feature():
    """Feature branch added caching — must be preserved."""
    assert AppConfig.CACHE_ENABLED is True
    assert AppConfig.CACHE_TTL == 300
    assert AppConfig.CACHE_MAX_SIZE == 1000
    assert AppConfig.CACHE_BACKEND == "redis"


def test_no_conflict_markers():
    """File must not contain merge conflict markers."""
    with open("config.py") as f:
        content = f.read()
    assert "<<<<<<<" not in content, "Conflict markers still present"
    assert "=======" not in content, "Conflict markers still present"
    assert ">>>>>>>" not in content, "Conflict markers still present"


def test_as_dict_includes_all():
    d = AppConfig.as_dict()
    assert "RATE_LIMIT_ENABLED" in d
    assert "CACHE_ENABLED" in d
    assert "APP_NAME" in d


def test_logging_preserved():
    assert AppConfig.LOG_LEVEL == "INFO"
    assert AppConfig.LOG_FORMAT == "json"
