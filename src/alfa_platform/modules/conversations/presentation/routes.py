from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from alfa_platform.api.dependencies.auth import get_current_user
from alfa_platform.api.dependencies.database import get_db_session
from alfa_platform.modules.auth.domain.entities import User
from alfa_platform.modules.conversations.application.archive_conversation import (
    ArchiveConversationUseCase,
)
from alfa_platform.modules.conversations.application.create_conversation import (
    CreateConversationUseCase,
)
from alfa_platform.modules.conversations.application.create_message import (
    CreateMessageUseCase,
)
from alfa_platform.modules.conversations.application.delete_conversation import (
    DeleteConversationUseCase,
)
from alfa_platform.modules.conversations.application.get_conversation import (
    GetConversationUseCase,
)
from alfa_platform.modules.conversations.application.list_conversations import (
    ListConversationsUseCase,
)
from alfa_platform.modules.conversations.application.list_messages import (
    ListMessagesUseCase,
)
from alfa_platform.modules.conversations.application.rename_conversation import (
    RenameConversationUseCase,
)
from alfa_platform.modules.conversations.infrastructure.repositories import (
    SQLAlchemyConversationRepository,
    SQLAlchemyMessageRepository,
)
from alfa_platform.modules.conversations.presentation.schemas import (
    ConversationCreateRequest,
    ConversationRenameRequest,
    ConversationResponse,
    MessageCreateRequest,
    MessageResponse,
)

router = APIRouter(
    prefix="/conversations",
    tags=["Conversations"],
)


@router.post(
    "",
    response_model=ConversationResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_conversation(
    data: ConversationCreateRequest,
    session: Annotated[AsyncSession, Depends(get_db_session)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> ConversationResponse:
    repository = SQLAlchemyConversationRepository(session)
    use_case = CreateConversationUseCase(repository)

    conversation = await use_case.execute(
        user_id=current_user.id,
        title=data.title,
    )

    return ConversationResponse.model_validate(conversation)


@router.get(
    "",
    response_model=list[ConversationResponse],
)
async def list_conversations(
    session: Annotated[AsyncSession, Depends(get_db_session)],
    current_user: Annotated[User, Depends(get_current_user)],
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[ConversationResponse]:
    repository = SQLAlchemyConversationRepository(session)
    use_case = ListConversationsUseCase(repository)

    conversations = await use_case.execute(
        user_id=current_user.id,
        limit=limit,
        offset=offset,
    )

    return [
        ConversationResponse.model_validate(conversation)
        for conversation in conversations
    ]


@router.get(
    "/{conversation_id}",
    response_model=ConversationResponse,
)
async def get_conversation(
    conversation_id: UUID,
    session: Annotated[AsyncSession, Depends(get_db_session)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> ConversationResponse:
    repository = SQLAlchemyConversationRepository(session)
    use_case = GetConversationUseCase(repository)

    conversation = await use_case.execute(
        conversation_id=conversation_id,
        user_id=current_user.id,
    )

    return ConversationResponse.model_validate(conversation)


@router.patch(
    "/{conversation_id}",
    response_model=ConversationResponse,
)
async def rename_conversation(
    conversation_id: UUID,
    data: ConversationRenameRequest,
    session: Annotated[AsyncSession, Depends(get_db_session)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> ConversationResponse:
    repository = SQLAlchemyConversationRepository(session)
    use_case = RenameConversationUseCase(repository)

    conversation = await use_case.execute(
        conversation_id=conversation_id,
        user_id=current_user.id,
        title=data.title,
    )

    return ConversationResponse.model_validate(conversation)


@router.post(
    "/{conversation_id}/archive",
    response_model=ConversationResponse,
)
async def archive_conversation(
    conversation_id: UUID,
    session: Annotated[AsyncSession, Depends(get_db_session)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> ConversationResponse:
    repository = SQLAlchemyConversationRepository(session)
    use_case = ArchiveConversationUseCase(repository)

    conversation = await use_case.execute(
        conversation_id=conversation_id,
        user_id=current_user.id,
    )

    return ConversationResponse.model_validate(conversation)


@router.delete(
    "/{conversation_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_conversation(
    conversation_id: UUID,
    session: Annotated[AsyncSession, Depends(get_db_session)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> Response:
    repository = SQLAlchemyConversationRepository(session)
    use_case = DeleteConversationUseCase(repository)

    await use_case.execute(
        conversation_id=conversation_id,
        user_id=current_user.id,
    )

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/{conversation_id}/messages",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_message(
    conversation_id: UUID,
    data: MessageCreateRequest,
    session: Annotated[AsyncSession, Depends(get_db_session)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> MessageResponse:
    repository = SQLAlchemyMessageRepository(session)
    use_case = CreateMessageUseCase(repository)

    message = await use_case.execute(
        conversation_id=conversation_id,
        user_id=current_user.id,
        content=data.content,
        metadata=data.metadata,
    )

    return MessageResponse.model_validate(message)


@router.get(
    "/{conversation_id}/messages",
    response_model=list[MessageResponse],
)
async def list_messages(
    conversation_id: UUID,
    session: Annotated[AsyncSession, Depends(get_db_session)],
    current_user: Annotated[User, Depends(get_current_user)],
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[MessageResponse]:
    repository = SQLAlchemyMessageRepository(session)
    use_case = ListMessagesUseCase(repository)

    messages = await use_case.execute(
        conversation_id=conversation_id,
        user_id=current_user.id,
        limit=limit,
        offset=offset,
    )

    return [MessageResponse.model_validate(message) for message in messages]
