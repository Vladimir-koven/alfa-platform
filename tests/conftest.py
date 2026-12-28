from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from alfa_platform.core.config import Settings, get_settings
from alfa_platform.main import create_app


@pytest.fixture
def test_settings() -> Settings:
    """Create settings for integration tests."""

    return Settings(
        _env_file=".env",
        app_env="testing",
        postgres_host="127.0.0.1",
        postgres_port=5432,
        postgres_db="alfa_platform_test",
        jwt_secret_key=SecretStr("test-only-secret-key-for-alfa-platform"),
    )


@pytest.fixture
def client(test_settings: Settings) -> Iterator[TestClient]:
    """Create a test client connected to the test database."""

    app = create_app(test_settings)

    # Use the same settings for dependencies as for the application.
    app.dependency_overrides[get_settings] = lambda: test_settings

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
