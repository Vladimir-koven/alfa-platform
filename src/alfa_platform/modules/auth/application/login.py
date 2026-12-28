from alfa_platform.modules.auth.application.password import PasswordService
from alfa_platform.modules.auth.application.protocols import TokenService
from alfa_platform.modules.auth.domain.protocols import UserRepository


class LoginUserUseCase:
    def __init__(
        self,
        user_repository: UserRepository,
        password_service: PasswordService,
        token_service: TokenService,
    ) -> None:
        self._user_repository = user_repository
        self._password_service = password_service
        self._token_service = token_service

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

        return self._token_service.create_access_token(user.id)
