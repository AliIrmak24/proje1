from pathlib import Path

import pytest

from app.services.lemma import lemma_candidates, tokenize
from app.services.reading_service import READING_FILE, LEVELS, level_profile, load_articles, share_up_to
from check_reading_levels import load_word_levels

FLUTTER_COPY = Path(__file__).resolve().parents[2] / "sozegitim-frontend_temel-2" / "assets" / "reading_articles.json"
MIN_SHARE_AT_LEVEL = 0.9  # Metindeki tanınan kelimelerin en az %90'ı metnin seviyesinde veya altında olmalı


@pytest.fixture(scope="module")
def word_levels():
    return load_word_levels()


def test_articles_are_valid_and_unique():
    articles = load_articles()
    assert len({a.id for a in articles}) == len(articles)
    for level in LEVELS:
        assert sum(a.level == level for a in articles) >= 5, level


def test_flutter_copy_matches_server():
    # Uygulama sunucuya ulaşamazsa aynı metinleri kendi içinden gösterir
    assert FLUTTER_COPY.read_bytes() == READING_FILE.read_bytes()


@pytest.mark.parametrize("article", load_articles(), ids=lambda a: a.id)
def test_vocabulary_matches_level(article, word_levels):
    profile = level_profile(article.content, word_levels)
    assert share_up_to(profile, article.level) >= MIN_SHARE_AT_LEVEL


@pytest.mark.parametrize("article", load_articles(), ids=lambda a: a.id)
def test_key_words_appear_in_text(article):
    # Sözlükte olmayan anahtar kelimelerin çevirisi uygulamada metnin kendi listesinden gösterilir
    stems = {c for token in tokenize(article.content) for c in lemma_candidates(token)}
    assert [k.word for k in article.key_words if k.word.lower() not in stems] == []


def test_lemma_candidates():
    assert "walk" in lemma_candidates("walked")
    assert "stop" in lemma_candidates("stopped")
    assert "happy" in lemma_candidates("happier")
    assert lemma_candidates("found")[0] == "find"
    assert lemma_candidates("children")[0] == "child"


def test_reading_api(client):
    articles = client.get("/api/reading/").json()
    assert len(articles) == len(load_articles())
    assert {a["level"] for a in client.get("/api/reading/?level=b1").json()} == {"B1"}
    assert client.get(f"/api/reading/{articles[0]['id']}").json()["title"] == articles[0]["title"]
    assert client.get("/api/reading/yok").status_code == 404


def test_lookup_finds_base_form(client):
    assert client.get("/api/words/lookup", params={"q": "Walked"}).json()["word"] == "walk"
    assert client.get("/api/words/lookup", params={"q": "children"}).json()["word"] == "child"
    assert client.get("/api/words/lookup", params={"q": "qwxz"}).status_code == 404


def test_add_word_to_cards(client, account):
    word_id = client.get("/api/words/lookup", params={"q": "habits"}).json()["id"]
    assert client.post("/api/learn/add", json={"word_id": word_id}).status_code == 401
    assert account.post("/api/learn/add", json={"word_id": word_id}).json() == {"added": True}
    assert account.post("/api/learn/add", json={"word_id": word_id}).json() == {"added": False}

    session = account.get("/api/learn/session?limit=5").json()
    assert session[0]["word"]["id"] == word_id
    assert session[0]["is_new"] is False
    assert account.post("/api/learn/add", json={"word_id": 10 ** 9}).status_code == 404
