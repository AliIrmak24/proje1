# app/services/reading_service.py
# Seviyeli okuma metinlerini paketlenen JSON dosyasından sunar

import collections
import json
from functools import lru_cache
from pathlib import Path
from app.schemas.reading_schema import ReadingArticle
from app.services.lemma import lemma_candidates, tokenize

READING_FILE = Path(__file__).resolve().parents[1] / "data" / "reading_articles.json"
LEVELS = ["A1", "A2", "B1", "B2", "C1", "C2"]

def level_profile(text: str, word_levels: dict[str, str]) -> dict:
    """Metindeki kelimeleri sözlük seviyelerine göre sayar; sözlükte olmayanları ayrıca listeler."""
    counts = collections.Counter()
    above: dict[str, list[str]] = collections.defaultdict(list)
    unknown = []
    for token in tokenize(text):
        level = next((word_levels[c] for c in lemma_candidates(token) if c in word_levels), None)
        if level is None:
            unknown.append(token)
            continue
        counts[level] += 1
        above[level].append(token.lower())
    return {"counts": counts, "words": above, "unknown": unknown}

def share_up_to(profile: dict, level: str) -> float:
    known = sum(profile["counts"].values())
    allowed = sum(profile["counts"][lvl] for lvl in LEVELS[: LEVELS.index(level) + 1])
    return allowed / known if known else 1.0

@lru_cache(maxsize=1)
def load_articles() -> tuple[ReadingArticle, ...]:
    raw = json.loads(READING_FILE.read_text(encoding="utf-8"))
    return tuple(ReadingArticle.model_validate(item) for item in raw)

class ReadingService:
    def list_articles(self, level: str | None = None) -> list[ReadingArticle]:
        articles = load_articles()
        if level:
            articles = [a for a in articles if a.level == level.upper().strip()]
        return list(articles)

    def get_article(self, article_id: str) -> ReadingArticle | None:
        return next((a for a in load_articles() if a.id == article_id), None)
