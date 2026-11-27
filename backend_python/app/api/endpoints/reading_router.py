# app/api/endpoints/reading_router.py
# Seviyeli okuma metinleri router'ı

from fastapi import APIRouter, HTTPException
from typing import List, Optional
from app.schemas.reading_schema import ReadingArticle
from app.services.reading_service import ReadingService

router = APIRouter()
reading_service = ReadingService()

@router.get("/", response_model=List[ReadingArticle], summary="Okuma metinlerini listele")
def list_articles(level: Optional[str] = None):
    return reading_service.list_articles(level)

@router.get("/{article_id}", response_model=ReadingArticle, summary="Tek bir okuma metnini getir")
def get_article(article_id: str):
    article = reading_service.get_article(article_id)
    if article is None:
        raise HTTPException(status_code=404, detail="Metin bulunamadı")
    return article
