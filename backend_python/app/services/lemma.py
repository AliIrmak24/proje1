# app/services/lemma.py
# Metindeki çekimli kelimeden ("walked", "children") sözlükteki olası kök biçimlerini üretir

import re

TOKEN = re.compile(r"[A-Za-z]+(?:[-'][A-Za-z]+)*")

IRREGULAR = {
    "am": "be", "is": "be", "are": "be", "was": "be", "were": "be", "been": "be", "being": "be",
    "has": "have", "had": "have", "does": "do", "did": "do", "done": "do",
    "went": "go", "gone": "go", "ate": "eat", "eaten": "eat", "saw": "see", "seen": "see",
    "took": "take", "taken": "take", "made": "make", "came": "come", "got": "get", "gotten": "get",
    "gave": "give", "given": "give", "found": "find", "thought": "think", "told": "tell", "said": "say",
    "knew": "know", "known": "know", "felt": "feel", "kept": "keep", "began": "begin", "begun": "begin",
    "brought": "bring", "bought": "buy", "caught": "catch", "taught": "teach", "wrote": "write",
    "written": "write", "spoke": "speak", "spoken": "speak", "ran": "run", "sat": "sit", "stood": "stand",
    "understood": "understand", "heard": "hear", "met": "meet", "paid": "pay", "sent": "send",
    "spent": "spend", "built": "build", "lost": "lose", "won": "win", "held": "hold", "fell": "fall",
    "fallen": "fall", "grew": "grow", "grown": "grow", "drew": "draw", "drawn": "draw", "drove": "drive",
    "driven": "drive", "rode": "ride", "flew": "fly", "flown": "fly", "threw": "throw", "thrown": "throw",
    "wore": "wear", "worn": "wear", "chose": "choose", "chosen": "choose", "forgot": "forget",
    "forgotten": "forget", "became": "become", "slept": "sleep", "woke": "wake", "woken": "wake",
    "sold": "sell", "sang": "sing", "sung": "sing", "swam": "swim", "broke": "break", "broken": "break",
    "hid": "hide", "hidden": "hide", "led": "lead", "meant": "mean", "fed": "feed", "fought": "fight",
    "shook": "shake", "stole": "steal", "stolen": "steal", "bent": "bend", "dug": "dig", "rang": "ring",
    "drank": "drink", "drunk": "drink", "lent": "lend", "laid": "lay",
    "children": "child", "men": "man", "women": "woman", "feet": "foot", "teeth": "tooth",
    "mice": "mouse", "geese": "goose", "won't": "will",
    "can't": "can", "shan't": "shall", "i'm": "i", "i've": "i", "i'd": "i", "i'll": "i",
}

def _undouble(stem: str) -> list[str]:
    # "stopped" -> "stopp" -> "stop", "bigger" -> "bigg" -> "big"
    if len(stem) >= 3 and stem[-1] == stem[-2] and stem[-1] not in "aeiouls":
        return [stem[:-1]]
    return []

def lemma_candidates(word: str) -> list[str]:
    """Olası sözlük biçimlerini en olasıdan başlayarak döndürür."""
    w = word.lower().strip("'-")
    # "found" metinde çoğunlukla "find" fiilidir, bu yüzden düzensiz kök önce gelir
    candidates = [IRREGULAR[w], w] if w in IRREGULAR else [w]

    if w.endswith("n't"):
        candidates.append(w[:-3])
    elif "'" in w:
        candidates.append(w.split("'")[0])

    rules = [
        ("iest", ["y"]), ("ier", ["y"]), ("ies", ["y"]), ("ied", ["y"]), ("ily", ["y"]),
        ("ves", ["f", "fe"]), ("es", [""]), ("s", [""]), ("ed", ["", "e"]), ("ing", ["", "e"]),
        ("est", ["", "e"]), ("er", ["", "e"]), ("ly", [""]),
    ]
    for suffix, replacements in rules:
        if w.endswith(suffix) and len(w) - len(suffix) >= 2:
            stem = w[: -len(suffix)]
            candidates += [stem + r for r in replacements]
            if suffix in ("ed", "ing", "er", "est"):
                candidates += _undouble(stem)

    return list(dict.fromkeys(c for c in candidates if c))

def tokenize(text: str) -> list[str]:
    return TOKEN.findall(text)
