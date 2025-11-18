# app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.db import Base, engine
from app.api.routes_user_profile import router as user_profile_router
from app.api.routes_content_loader import router as content_loader_router

# 👇 import models so SQLAlchemy sees Topic & TopicContent
from app.models import topic as topic_models  # noqa: F401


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

  # Create tables (dev only; use migrations in prod)
  Base.metadata.create_all(bind=engine)

  # Existing routes
  app.include_router(
      user_profile_router,
      prefix=settings.API_V1_PREFIX,
  )

  # New content loader routes
  app.include_router(
      content_loader_router,
      prefix=settings.API_V1_PREFIX,
  )

  return app


app = create_app()