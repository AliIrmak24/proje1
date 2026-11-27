# -*- coding: utf-8 -*-
"""
Okuma metinlerinin kelime seviyelerini sözlüğe göre raporlar.

Kullanım:
    python check_reading_levels.py

Her metin için kelimelerin yüzde kaçının metnin seviyesinde veya altında olduğunu
ve seviyesinin üstündeki kelimeleri yazar. Testler aynı ölçütü kullanır.
"""
import gzip
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.services.dictionary_loader import DICTIONARY_FILE
from app.services.reading_service import LEVELS, level_profile, load_articles, share_up_to

def load_word_levels() -> dict[str, str]:
    levels = {}
    for line in gzip.decompress(DICTIONARY_FILE.read_bytes()).decode("utf-8").splitlines():
        entry = json.loads(line)
        levels.setdefault(entry["word"].lower(), entry["level"])
    return levels

def main():
    sys.stdout.reconfigure(encoding="utf-8")
    word_levels = load_word_levels()
    for article in load_articles():
        profile = level_profile(article.content, word_levels)
        harder = sorted({w for lvl in LEVELS[LEVELS.index(article.level) + 1:] for w in profile["words"][lvl]})
        print(f"{article.level} {article.id}: %{share_up_to(profile, article.level) * 100:.1f} "
              f"seviyede, {len(article.content.split())} kelime")
        if harder:
            print("   üstü:", ", ".join(harder))

if __name__ == "__main__":
    main()
