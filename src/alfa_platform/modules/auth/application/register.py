from alfa_platform.modules.auth.application.password import PasswordService
from alfa_platform.modules.auth.domain.entities import User
from alfa_platform.modules.auth.domain.protocols import UserRepository


class RegisterUserUseCase:
    def __init__(
        self,
        user_repository: UserRepository,
        password_service: PasswordService,
    ) -> None:
        self._user_repository = user_repository
        self._password_service = password_service

    async def execute(self, email: str, password: str) -> User:
        normalized_email = email.strip().lower()

        existing_user = await self._user_repository.get_by_email(normalized_email)

        if existing_user is not None:
            raise ValueError("User with this email already exists")

        password_hash = self._password_service.hash(password)

        user = User(
            email=normalized_email,
            password_hash=password_hash,
        )

        return await self._user_repository.create(user)
