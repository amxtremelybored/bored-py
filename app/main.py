# app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.db import Base, engine

from app.api.routes_user_profile import router as user_profile_router
from app.api.routes_content_loader import router as content_loader_router
from app.api.routes_user_preferences import router as user_preferences_router

# 👇 This import ensures all models (__init__.py) are loaded
from app import models  # noqa: F401


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.PROJECT_NAME)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Dev-only – creates Topic, TopicContent, UserProfile, UserPreference, etc.
    Base.metadata.create_all(bind=engine)

    app.include_router(user_profile_router, prefix=settings.API_V1_PREFIX)
    app.include_router(content_loader_router, prefix=settings.API_V1_PREFIX)
    app.include_router(user_preferences_router, prefix=settings.API_V1_PREFIX)

    return app


app = create_app()