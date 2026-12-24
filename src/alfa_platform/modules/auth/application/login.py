from datetime import UTC, datetime, timedelta

import jwt

from alfa_platform.modules.auth.application.password import PasswordService
from alfa_platform.modules.auth.domain.protocols import UserRepository


class LoginUserUseCase:
    def __init__(
        self,
        user_repository: UserRepository,
        password_service: PasswordService,
        secret_key: str,
        algorithm: str = "HS256",
        access_token_expire_minutes: int = 15,
    ) -> None:
        self._user_repository = user_repository
        self._password_service = password_service
        self._secret_key = secret_key
        self._algorithm = algorithm
        self._access_token_expire_minutes = access_token_expire_minutes

    async def execute(self, email: str, password: str) -> str:
        user = await self._user_repository.get_by_email(email)

        if (
            user is None
            or not user.is_active
            or not self._password_service.verify(
                password,
                user.password_hash,
            )
        ):
            raise ValueError("Invalid email or password")

        now = datetime.now(UTC)
        expires_at = now + timedelta(minutes=self._access_token_expire_minutes)

        payload = {
            "sub": str(user.id),
            "iat": now,
            "exp": expires_at,
        }

        return jwt.encode(
            payload,
            self._secret_key,
            algorithm=self._algorithm,
        )
