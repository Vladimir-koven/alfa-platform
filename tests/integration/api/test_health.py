from fastapi import Query
from fastapi.testclient import TestClient

from alfa_platform.core.config import Settings
from alfa_platform.core.exceptions import AppException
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
        jwt_secret_key="test-only-secret-key-for-alfa-platform",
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


def test_validation_error_uses_standard_format() -> None:
    app = create_app(create_test_settings())

    @app.get("/test-validation")
    async def test_validation(value: int = Query(...)) -> dict:
        return {"value": value}

    with TestClient(app) as client:
        response = client.get("/test-validation", params={"value": "invalid"})

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert response.json()["error"]["message"] == "Request validation failed"


def test_application_exception_uses_standard_format() -> None:
    app = create_app(create_test_settings())

    @app.get("/test-app-error")
    async def test_app_error() -> None:
        raise AppException(
            code="RESOURCE_NOT_FOUND",
            message="Requested resource was not found",
            status_code=404,
        )

    with TestClient(app) as client:
        response = client.get("/test-app-error")

    assert response.status_code == 404
    assert response.json() == {
        "error": {
            "code": "RESOURCE_NOT_FOUND",
            "message": "Requested resource was not found",
            "details": None,
        }
    }


def test_unexpected_exception_returns_safe_response() -> None:
    app = create_app(create_test_settings())

    @app.get("/test-internal-error")
    async def test_internal_error() -> None:
        raise RuntimeError("Sensitive internal information")

    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.get("/test-internal-error")

    assert response.status_code == 500
    assert response.json() == {
        "error": {
            "code": "INTERNAL_SERVER_ERROR",
            "message": "An unexpected error occurred",
            "details": None,
        }
    }
