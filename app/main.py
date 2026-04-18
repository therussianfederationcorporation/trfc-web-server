from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import close_mongo_connection, connect_to_mongo, ensure_indexes
from app.routers import auth, forms, health


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    _ = get_settings()
    await connect_to_mongo()
    await ensure_indexes()
    yield
    await close_mongo_connection()


def create_app() -> FastAPI:
    application = FastAPI(
        title="TRFC Web Server",
        version="0.1.0",
        lifespan=lifespan,
    )
    application.include_router(health.router)
    application.include_router(auth.router)
    application.include_router(forms.router)
    return application


app = create_app()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # allow all origins
    allow_credentials=False,
    allow_methods=["*"],  # allow all HTTP methods
    allow_headers=["*"],  # allow all headers
)
