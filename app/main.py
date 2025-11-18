# app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.db import Base, engine
from app.api.routes_user_profile import router as user_profile_router


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.PROJECT_NAME)

    # CORS (dev; tighten for prod)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Create tables (dev only; use migrations in prod)
    Base.metadata.create_all(bind=engine)

    # Mount routes under /api
    app.include_router(
        user_profile_router,
        prefix=settings.API_V1_PREFIX,
    )

    return app


app = create_app()