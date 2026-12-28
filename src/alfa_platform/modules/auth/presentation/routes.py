from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from alfa_platform.api.dependencies.auth import (
    get_current_user,
    get_jwt_service,
)
from alfa_platform.api.dependencies.database import get_db_session
from alfa_platform.core.config import Settings, get_settings
from alfa_platform.modules.auth.application.login import LoginUserUseCase
from alfa_platform.modules.auth.application.password import PasswordService
from alfa_platform.modules.auth.application.register import (
    RegisterUserUseCase,
)
from alfa_platform.modules.auth.domain.entities import User
from alfa_platform.modules.auth.infrastructure.jwt import JWTService
from alfa_platform.modules.auth.infrastructure.repositories import (
    SQLAlchemyUserRepository,
)
from alfa_platform.modules.auth.presentation.schemas import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register(
    data: RegisterRequest,
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> UserResponse:
    repository = SQLAlchemyUserRepository(session)
    use_case = RegisterUserUseCase(
        user_repository=repository,
        password_service=PasswordService(),
    )

    try:
        user = await use_case.execute(
            email=str(data.email),
            password=data.password,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc
    except IntegrityError as exc:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User with this email already exists",
        ) from exc

    return UserResponse(
        id=user.id,
        email=user.email,
        is_active=user.is_active,
        created_at=user.created_at,
    )


@router.post(
    "/login",
    response_model=TokenResponse,
)
async def login(
    data: LoginRequest,
    session: Annotated[AsyncSession, Depends(get_db_session)],
    jwt_service: Annotated[JWTService, Depends(get_jwt_service)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> TokenResponse:
    repository = SQLAlchemyUserRepository(session)
    use_case = LoginUserUseCase(
        user_repository=repository,
        password_service=PasswordService(),
        token_service=jwt_service,
    )

    try:
        access_token = await use_case.execute(
            email=str(data.email),
            password=data.password,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    return TokenResponse(
        access_token=access_token,
        expires_in=settings.jwt_access_token_expire_minutes * 60,
    )


@router.get(
    "/me",
    response_model=UserResponse,
)
async def get_me(
    current_user: Annotated[User, Depends(get_current_user)],
) -> UserResponse:
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        is_active=current_user.is_active,
        created_at=current_user.created_at,
    )
