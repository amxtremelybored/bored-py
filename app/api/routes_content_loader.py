# app/api/routes_content_loader.py
from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.repositories.topic_repository import TopicRepository
from app.schemas.topic import TopicRead, TopicWithContents
from app.services.content_loader_service import (
    TOPICS_TO_EMOJI,
    load_content_for_topic,
)

router = APIRouter(prefix="/content", tags=["content"])


@router.get("/topics", response_model=List[TopicRead])
def list_topics(db: Session = Depends(get_db)):
    repo = TopicRepository(db)
    topics = repo.list_topics()
    return topics



@router.get("/topics/{topic_name}", response_model=TopicWithContents)
def get_topic(topic_name: str, db: Session = Depends(get_db)):
    repo = TopicRepository(db)
    topic = repo.get_topic_with_contents(topic_name)
    if not topic:
        # simple 404; you can raise HTTPException if you want
        from fastapi import HTTPException

        raise HTTPException(status_code=404, detail="Topic not found")
    return topic


@router.post("/load-one", response_model=TopicWithContents)
def load_one_topic(
    topic_name: str,
    force: bool = False,
    db: Session = Depends(get_db),
):
    """
    Load (or reload) 20 facts for a single topic into DB.

    Example:
      POST /api/v1/content/load-one?topic_name=Indian%20Astrology&force=true
    """
    if topic_name not in TOPICS_TO_EMOJI:
        from fastapi import HTTPException

        raise HTTPException(
            status_code=400,
            detail={
                "message": f"Unknown topic: {topic_name}",
                "available_topics": list(TOPICS_TO_EMOJI.keys()),
            },
        )

    emoji = TOPICS_TO_EMOJI[topic_name]
    topic = load_content_for_topic(db, topic_name, emoji, force_reload=force)
    return topic


@router.post("/load-all")
def load_all_topics_endpoint(
    force: bool = False,
    db: Session = Depends(get_db),
):
    """
    Kick off loading for ALL topics through the API.
    Be aware this can take a while if you have many topics.
    """
    repo = TopicRepository(db)
    errors = []
    processed = 0

    for name, emoji in TOPICS_TO_EMOJI.items():
        try:
            load_content_for_topic(db, name, emoji, force_reload=force)
            processed += 1
        except Exception as ex:
            db.rollback()
            errors.append(f"{name}: {ex}")

    return {
        "status": "ok" if not errors else "partial",
        "topics_processed": processed,
        "force_reload": force,
        "errors": errors,
    }