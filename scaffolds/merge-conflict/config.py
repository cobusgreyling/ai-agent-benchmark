"""Application configuration. Has a merge conflict that needs resolving."""


class AppConfig:
    # Base settings (no conflict)
    APP_NAME = "MyService"
    VERSION = "2.1.0"
    DEBUG = False

    # Database settings (no conflict)
    DB_HOST = "localhost"
    DB_PORT = 5432
    DB_NAME = "myservice"
    DB_POOL_SIZE = 10

    # API settings (no conflict)
    API_PREFIX = "/api/v2"
    API_TIMEOUT = 30

<<<<<<< HEAD
    # Rate limiting (added on main)
    RATE_LIMIT_ENABLED = True
    RATE_LIMIT_REQUESTS = 100
    RATE_LIMIT_WINDOW = 60
    RATE_LIMIT_BURST = 20
=======
    # Caching (added on feature branch)
    CACHE_ENABLED = True
    CACHE_TTL = 300
    CACHE_MAX_SIZE = 1000
    CACHE_BACKEND = "redis"
>>>>>>> feature/caching

    # Logging (no conflict)
    LOG_LEVEL = "INFO"
    LOG_FORMAT = "json"

    @classmethod
    def as_dict(cls):
        return {
            key: getattr(cls, key)
            for key in dir(cls)
            if not key.startswith("_") and key.isupper()
        }
