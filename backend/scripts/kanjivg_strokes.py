"""Stiahne poradie ťahov z KanjiVG pre všetky jednoznakové položky balíčka.

Použitie (z priečinka backend/):
    uv run python scripts/kanjivg_strokes.py ../languages/ja/kana/hiragana.yaml

Výsledok uloží do súboru uvedeného v poli `strokes` balíčka, napr.
hiragana.strokes.json: {"あ": ["M31.01,33c...", ...], ...}
Každý reťazec je SVG cesta jedného ťahu v poradí písania, v súradniciach 0–109.

KanjiVG: https://kanjivg.tagaini.net, licencia CC BY-SA 3.0 (Ulrich Apel a prispievatelia).
"""

import json
import re
import sys
import urllib.request
from pathlib import Path

import yaml

URL = "https://raw.githubusercontent.com/KanjiVG/kanjivg/master/kanji/{code:05x}.svg"
PATH_RE = re.compile(r'<path id="kvg:[0-9a-f]+-s(\d+)"[^>]* d="([^"]+)"')


def strokes_for(char: str) -> list[str]:
    with urllib.request.urlopen(URL.format(code=ord(char)), timeout=30) as response:
        svg = response.read().decode("utf-8")
    strokes = sorted((int(n), d) for n, d in PATH_RE.findall(svg))
    if not strokes:
        raise ValueError(f"Pre znak {char} sa nenašli ťahy.")
    return [d for _, d in strokes]


def main(deck_path: str) -> None:
    deck_file = Path(deck_path)
    deck = yaml.safe_load(deck_file.read_text(encoding="utf-8"))
    chars = [
        item["text"]
        for group in deck["groups"]
        for item in group["items"]
        if len(item["text"]) == 1
    ]
    # Znaky, ktoré nie sú samostatnou položkou, ale treba ich vedieť napísať (ゃ, っ, ー…).
    chars += [char for char in deck.get("extra_strokes", "") if char not in chars]
    result = {}
    for char in chars:
        result[char] = strokes_for(char)
        print(f"{char}: {len(result[char])} ťahy")
    out = deck_file.parent / deck["strokes"]
    out.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Uložené: {out}")


if __name__ == "__main__":
    main(sys.argv[1])
