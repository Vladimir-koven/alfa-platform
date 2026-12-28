Сводка 21.12
Пока это модульный монолит но код разделён на независимые логические модули

Общие компоненты, которые используются разными модулями
config.py	- Настройки приложения, переменные окружения, параметры PostgreSQL
logging.py	- Настройка Loguru и перехват логов Uvicorn
exceptions/base.py	- Базовое исключение AppException
exceptions/handlers.py	- Единый формат обработки HTTP-, validation- и внутренних ошибок

api/ - HTTP
router.py	- Объединение API-маршрутов
routes/health.py	- Endpoint проверки доступности приложения
dependencies/	- Будущие зависимости FastAPI

modules/ — бизнес-модули
Здесь располагается основная функциональность платформы

Сейчас главный реализуемый модуль — conversations. Он разделён на четыре слоя:
Domain — доменный слой
entities.py:	Сущность Conversation, статусы, переименование и архивирование
message.py: Сущность Message, роли сообщений, проверка содержимого
repositories.py: Абстрактный контракт ConversationRepository
message_repositories.py: Контракт для операций с сообщениями 

Application — прикладной слой
create_conversation.py: Создание диалога
get_conversation.py:	Получение диалога
list_conversations.py:	Список диалогов пользователя
archive_conversation.py:	Архивирование
rename_conversation.py:	Переименование
delete_conversation.py:	Удаление

Infrastructure — реализация хранения. Он реализует контракт ConversationRepository и выполняет реальные операции в PostgreSQL через SQLAlchemy AsyncSession. repositories.py содержит SQLAlchemyConversationRepository
infrastructure/database/ — подключение к БД
base.py:	Базовый класс SQLAlchemy Base
session.py:	Асинхронный engine, фабрика сессий, проверка подключения
models/conversation.py:	ORM-модель таблицы conversations
models/message.py:	ORM-модель таблицы messages
models/__init__.py:	Регистрация ORM-моделей

Presentation
HTTP API, схемы запросов и ответов


tests/ — тесты
test_health.py — проверка FastAPI и endpoint /health.
test_create_conversation.py — тесты сценариев работы с диалогами и тестовый in-memory репозиторий.

Что уже реализовано
Python 3.12 и Poetry
FastAPI и Uvicorn
Loguru
Ruff и pre-commit
Docker Compose
PostgreSQL 17
SQLAlchemy Async
Alembic и первая миграция

Бизнес-логика
Conversation и Message
Контракты репозиториев
Шесть Use Cases
PostgreSQL-реализация ConversationRepository

API
Health endpoint
Централизованная обработка ошибок
Swagger /docs