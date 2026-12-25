from typing import Annotated
from uuid import UUID

import jwt
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from alfa_platform.api.dependencies.database import get_db_session
from alfa_platform.core.config import Settings
from alfa_platform.modules.auth.domain.entities import User
from alfa_platform.modules.auth.infrastructure.jwt import JWTService
from alfa_platform.modules.auth.infrastructure.repositories import (
    SQLAlchemyUserRepository,
)

bearer_scheme = HTTPBearer(auto_error=False)


def get_jwt_service(request: Request) -> JWTService:
    settings: Settings = request.app.state.settings

    return JWTService(
        secret_key=settings.jwt_secret_key.get_secret_value(),
        algorithm=settings.jwt_algorithm,
        access_token_expire_minutes=(settings.jwt_access_token_expire_minutes),
    )


async def get_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ],
    session: Annotated[
        AsyncSession,
        Depends(get_db_session),
    ],
    jwt_service: Annotated[
        JWTService,
        Depends(get_jwt_service),
    ],
) -> User:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise unauthorized

    try:
        payload = jwt_service.decode_access_token(credentials.credentials)
        user_id = UUID(payload["sub"])
    except (jwt.InvalidTokenError, ValueError, KeyError):
        raise unauthorized from None

    repository = SQLAlchemyUserRepository(session)
    user = await repository.get_by_id(user_id)

    if user is None or not user.is_active:
        raise unauthorized

    return user
