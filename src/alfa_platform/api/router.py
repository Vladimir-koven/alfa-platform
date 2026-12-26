from fastapi import APIRouter

from alfa_platform.api.routes import health
from alfa_platform.modules.auth.presentation.routes import (
    router as auth_router,
)

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(auth_router, prefix="/api/v1")
