"""FastAPI application entry: builds and exposes the ASGI `app`."""

from fastapi import FastAPI

from nutrios.core.config import settings
from nutrios.routers import health, nutrition, rag


def create_app() -> FastAPI:
    application = FastAPI(
        title=settings.project_name,
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )
    application.include_router(health.router)
    application.include_router(
        nutrition.router,
        prefix=settings.api_v1_prefix,
    )
    application.include_router(
        rag.router,
        prefix=settings.api_v1_prefix,
    )
    return application


app = create_app()
