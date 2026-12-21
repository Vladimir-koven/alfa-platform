from fastapi.testclient import TestClient

from alfa_platform.core.config import Settings
from alfa_platform.main import create_app


def create_test_settings(
    app_env: str = "testing",
    app_name: str = "Alfa Platform Test",
) -> Settings:
    """Create isolated settings for tests."""

    return Settings(
        app_name=app_name,
        app_env=app_env,
        log_level="WARNING",
        _env_file=None,
    )


def test_health_check_returns_ok() -> None:
    app = create_app(create_test_settings())

    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "app_name": "Alfa Platform Test",
    }


def test_testing_environment_disables_debug() -> None:
    app = create_app(create_test_settings())

    assert app.debug is False


def test_production_environment_disables_debug() -> None:
    settings = create_test_settings(app_env="production")
    app = create_app(settings)

    assert app.debug is False


def test_development_environment_enables_debug() -> None:
    settings = create_test_settings(app_env="development")
    app = create_app(settings)

    assert app.debug is True
