# Obsah jazykov

Každý jazyk má vlastný priečinok pomenovaný kódom ISO 639-1 (napr. `ja`).
Jadro aplikácie nepozná konkrétny jazyk: číta len súbory v týchto priečinkoch.

Povinný je súbor `language.yaml` s metadátami (názov, systém úrovní, písma, locale pre reč).
Kód v ňom musí byť rovnaký ako názov priečinka.

Plánované podpriečinky (pribudnú spolu s obsahom):

- `kana/`, `kanji/` – znaky a poradie ťahov
- `vocab/` – slovná zásoba
- `grammar/` – gramatické body
- `lessons/` – lekcie kombinujúce viac zručností
- `texts/` – texty na čítanie podľa úrovne
- `audio/` – vopred vygenerované nahrávky

Pri obsahu z otvorených zdrojov (JMdict, KANJIDIC, KanjiVG, Tatoeba) uvádzame zdroj a licenciu.
