# Linguara

## Čo je Linguara
Profesionálna viacjazyčná aplikácia na učenie jazykov. Hlavný dôraz je na kvalitu výučby, nie na gamifikáciu. Používateľ sa má jazyk naozaj naučiť: hovoriť, počúvať, čítať aj písať.

## Jazyky
- Prvý jazyk: japončina (hiragana, katakana, kanji, gramatika, slovná zásoba, výslovnosť).
- Druhý jazyk: španielčina zo Španielska (es-ES, tvar vosotros, coche, piso), úrovne CEFR A1 → C2.
- Ďalšie jazyky pribudnú neskôr. Architektúra musí byť od začiatku viacjazyčná: obsah každého jazyka je oddelený (napr. languages/ja/) a jadro aplikácie nie je viazané na konkrétny jazyk.
- Rozhranie aplikácie: zatiaľ slovenčina, s možnosťou pridať ďalšie jazyky rozhrania.

## Platforma
- Webová aplikácia, ktorá funguje v prehliadači na počítači aj na mobile (responzívny dizajn).
- Do budúcna zvážiť PWA (inštalácia na plochu, offline režim).
- Hovorenie a počúvanie cez prehliadač: mikrofón, prehrávanie zvuku, rozpoznávanie a syntéza reči.

## Štyri zručnosti
1. Čítanie: texty podľa úrovne, postupne od kany ku kanji.
2. Písanie: písanie znakov vrátane poradia ťahov, tvorba viet.
3. Počúvanie: nahrávky a cvičenia na porozumenie.
4. Hovorenie: precvičovanie výslovnosti a konverzácie.

## Princípy výučby
- Postup podľa úrovní (napr. JLPT N5 → N1 pri japončine, CEFR A1 → C2 pri iných jazykoch).
- Opakovanie s rozostupmi (spaced repetition) pre slovíčka a znaky.
- Každá lekcia kombinuje viacero zručností.
- Sledovanie pokroku používateľa.

## Zásady práce
- Pred väčšími zmenami navrhni plán a počkaj na schválenie.
- Kód píš čisto, s komentármi tam, kde to pomáha.
- Tento súbor priebežne aktualizuj, keď sa rozhodneme o niečom dôležitom.

## Rozhodnutia

### Kontext
- Aplikácia je zatiaľ na osobné použitie (1 až 2 používatelia); rozpočet je malý, preferujeme bezplatné alebo lacné služby.
- Autor ovláda Python a SQL, JavaScript mierne; je ochotný učiť sa nové technológie.
- Vývoj prebieha na Windowse, bez Dockeru.
- Úroveň japončiny autora: úplný začiatočník. Obsah začína od kany.

### Technológie
- Frontend: SvelteKit + TypeScript.
- Backend: Python, FastAPI, Pydantic.
- Databáza: SQLAlchemy + Alembic (migrácie). Lokálne SQLite, online PostgreSQL (bezplatný Supabase alebo Neon).
- Prihlasovanie: jednoduché vlastné, bez verejnej registrácie. Účty zakladá správca (`python -m app.cli create-user`), heslá sú hashované Argon2 (pwdlib), prihlásenie cez HttpOnly session cookie; v databáze je len hash tokenu.
- Opakovanie s rozostupmi: algoritmus FSRS (Python knižnica `fsrs`). Karta = položka obsahu (jazyk + kľúč, napr. `ja` + `hiragana:a`) v jednej zo štyroch zručností; obsah zostáva v súboroch, databáza drží len pokrok používateľa.
- Časy sa v databáze ukladajú vždy v UTC s časovou zónou.
- Hovorenie a výslovnosť: Azure Speech, Pronunciation Assessment (ja-JP), bezplatná úroveň F0.
- Syntéza reči: Azure neurónové hlasy; audio sa generuje vopred a ukladá. Dočasne (kým nie je Azure účet) sa používa syntéza reči v prehliadači (Web Speech API).
- Písanie znakov: dáta o poradí ťahov z KanjiVG.
- Obsah: otvorené zdroje (JMdict, KANJIDIC, KanjiVG, Tatoeba) s uvedením licencie, doplnené obsahom generovaným Claudom.
- Hosting: frontend na Cloudflare Pages, backend na Render (free); pri potrebe lacný VPS.
- Offline režim a PWA nie sú súčasťou prvej verzie.

### Štruktúra priečinkov
```
langapp/
├── backend/            # FastAPI: app/{api,core,models,services,languages}, migrations/, tests/
├── frontend/           # SvelteKit: src/{lib,routes,i18n}
├── languages/
│   └── ja/             # language.yaml, kana/, kanji/, vocab/, grammar/, lessons/, texts/, audio/
└── docs/
```
- Jadro aplikácie číta obsah jazyka z `languages/<kód>/` cez spoločné rozhranie; nový jazyk = nový priečinok.
- Texty rozhrania sú v `frontend/src/i18n/` (zatiaľ `sk.json`).

### Formát obsahu
- `language.yaml` vymenúva balíčky (`decks`) v poradí učenia, napr. `kana/hiragana.yaml`.
- Balíček = skupiny (lekcie) s položkami. Položka: `key` (trvalý, viaže sa naň pokrok, nemeniť), `text`, `reading`, voliteľne `meaning` (slovíčka), `kanji`, `note`, `examples`, `skills`, ťahy.
- Slovíčka sa zatiaľ zapisujú kanou (`text`), kanji je v poli `kanji` na neskoršie lekcie. Frázy sa iba čítajú a počúvajú.
- Písanie položky ide znak po znaku; ťahy znakov sa berú zo všetkých balíčkov jazyka (malé ゃ, っ, ー sú v `extra_strokes` balíčkov kany).
- Balíček má `kind`: `characters` (znaky), `words` (slovíčka), `sentences` (vety), `kanji` alebo `texts` (texty na čítanie); podľa neho sa volia cvičenia.
- Texty (`texts/`; `texts-2.yaml` s kanji a celou vetou kanou v `kana`, prepínač „Kana“): skupina = jeden text s `note` (úvod), `glossary` (nové slová) a `questions` (`question`, `options`, `answer`, ktorá musí byť medzi možnosťami); položky sú vety textu v poradí, pri rozhovore je rečník v `note`. Text sa číta celý naraz (latinka a preklad sa dajú zapnúť), potom otázky; vety idú do opakovania ako vety (čítanie a počúvanie).
- Kanji (`kanji/`): položka má `meaning`, `onyomi` (katakanou), `kunyomi` (hiraganou, okurigana v zátvorke), `reading` v latinke a príklady. Cvičenia: čítanie = kanji → význam, počúvanie = zaznie prvý príklad (山 → やま) → vyber kanji (znaky z počutého slova nie sú medzi nesprávnymi možnosťami), písanie = význam a čítania → kanji.
- Cvičenia so slovíčkami: čítanie = slovo → význam, počúvanie = zvuk → význam, písanie = význam → slovo kanou.
- Slovíčka zapísané kanji (`vocab/n5-kanji-words.yaml`, `vocab/kanji-words-2.yaml`): už známe slová v bežnom zápise; `text` = zápis s kanji, `kana` = čítanie kanou, kľúč `kword:<kľúč pôvodného slova>`. Cvičenia: čítanie = zápis → čítanie kanou, počúvanie = zvuk → zápis, písanie = význam a kana → zápis s kanji. Zaradené sú len slová, ktorých kanji už boli v balíčku kanji.
- Gramatika (`grammar/`): lekcia má `pattern` a `explanation` (odseky oddelené prázdnym riadkom), položky sú vety. V `text` vety oddeľujú medzery dieliky; zobrazuje sa bez medzier. Písanie vety = skladanie z dielikov (tvorba viet).
- Vety v gramatike používajú len slová, ktoré už boli v slovíčkach; nové slová sa uvedú vo vysvetlení.
- Hodnoty, ktoré YAML môže pokladať za bool/číslo (napr. `no`, `on`), sa píšu v úvodzovkách.
- Poradie ťahov sa generuje z KanjiVG skriptom `backend/scripts/kanjivg_strokes.py`; zdroje a licencie sú v `languages/<kód>/ATTRIBUTION.md`.
- Lekcia: predstavenie položiek → cvičenia (čítanie, počúvanie, písanie) → položky sa zaradia do FSRS (prvé hodnotenie „dobre“).
- Hodnotenie pri opakovaní je automatické: správne = dobre, zle = znovu; pri písaní 0 chýb = dobre, 1–2 = ťažké, viac = znovu.
- Ťah pri písaní sa kontroluje porovnaním s KanjiVG (tvar, poloha, smer), viď `frontend/src/lib/strokes.ts`.
- Hovorenie: prehliadač nahrá hlas (MediaRecorder), prevedie ho na WAV 16 kHz mono (`frontend/src/lib/recorder.ts`) a backend ho pošle do Azure REST API pre krátke nahrávky s hlavičkou `Pronunciation-Assessment` (`backend/app/services/pronunciation.py`). Text na porovnanie je `Item.spoken_text()` (pri kanji prvý príklad). Kľúč je len v `backend/.env` (`LINGUARA_AZURE_SPEECH_KEY`, `LINGUARA_AZURE_SPEECH_REGION`); bez neho je hovorenie skryté. Hovorenie zatiaľ nie je karta FSRS, je to spätná väzba v lekcii a po cvičení a samostatná stránka „Hovorenie“ (`/speak/<jazyk>`): náhodné naučené vety (`GET /api/languages/<kód>/speaking`), používateľ ich povie podľa prekladu (nápoveda = pomiešané slová), Azure ohodnotí, potom sa ukáže správna veta.
- Jazyk v `language.yaml` určuje: `order` (poradie na prehľade), `word_spacing` (japončina `false`: vety bez medzier; latinka `true`), `writing` (`strokes` = ťahmi, `typing` = na klávesnici) a `keyboard` (tlačidlá so znakmi navyše, napr. á, ñ, ¿).
- Španielčina (`languages/es/`): balíčky výslovnosť (`pronunciation/`), slovíčka, gramatika, čítanie a počúvanie A1 → B2 (kľúče gramatiky `grammar:a2-…`, `grammar:b1-…`, `grammar:b2-…`). Podstatné mená sa učia so členom (`el libro`); `reading` sa nepíše. Kľúč slovíčka = `vocab:` + text malými písmenami s pomlčkami (`vocab:la-casa`). Písanie = napísať slovo na klávesnici (`frontend/src/lib/typing.ts`): presne = dobre, len diakritika = ťažké, inak znovu; pri písaní sa nehrá zvuk.
- Počúvanie s porozumením: balíček textov s `listening: true` (napr. `texts/n5-listening.yaml`). Rozhovor najprv len zaznie (repliky po sebe, rečník v `note` dostane iný hlas alebo výšku hlasu), potom otázky a až potom prepis (`ListeningText.svelte`). Náhľad lekcie text neprezrádza.
