# Linguara

Viacjazyčná webová aplikácia na učenie jazykov. Prvý jazyk je japončina.
Ciele, princípy a technologické rozhodnutia sú v [CLAUDE.md](CLAUDE.md).

## Štruktúra

| Priečinok     | Obsah                                                   |
| ------------- | ------------------------------------------------------- |
| `backend/`    | API v Pythone (FastAPI)                                 |
| `frontend/`   | Webové rozhranie (SvelteKit + TypeScript)               |
| `languages/`  | Obsah jednotlivých jazykov, napr. `languages/ja/`       |
| `docs/`       | Dokumentácia                                            |

## Spustenie na Windowse

### 1. Jednorazová inštalácia nástrojov

V PowerShelli:

```powershell
winget install --id astral-sh.uv        # správca Pythonu a balíčkov (Python 3.12 si stiahne sám)
winget install --id OpenJS.NodeJS.LTS   # Node.js pre frontend
winget install --id Git.Git             # ak ešte nemáš Git
```

Potom zatvor a znova otvor terminál, aby sa načítali nové príkazy.

> **PowerShell a `npm`:** ak PowerShell hlási, že `npm.ps1` nemôže spustiť, lebo je
> vypnuté spúšťanie skriptov, povoľ ich raz pre svoj účet:
>
> ```powershell
> Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
> ```
>
> Alternatíva bez zmeny nastavení: písať `npm.cmd` namiesto `npm` (napr. `npm.cmd install`),
> alebo použiť klasický príkazový riadok (`cmd`).

### 2. Backend (terminál č. 1)

```powershell
cd backend
uv sync                                       # vytvorí .venv a nainštaluje závislosti
uv run alembic upgrade head                   # vytvorí/aktualizuje databázu (backend/linguara.db)
uv run uvicorn app.main:app --reload          # http://localhost:8000
```

`alembic upgrade head` spusti aj po každom stiahnutí zmien, ktoré pridávajú migrácie.

**Založenie účtu** (verejná registrácia nie je, účty zakladá správca):

```powershell
uv run python -m app.cli create-user lukas --name "Lukáš"   # opýta sa na heslo (aspoň 8 znakov)
uv run python -m app.cli set-password lukas                 # zmena zabudnutého hesla
```

Dokumentácia API je na http://localhost:8000/docs.

### 3. Frontend (terminál č. 2)

```powershell
cd frontend
npm install
npm run dev                                   # http://localhost:5173
```

Frontend počas vývoja posiela volania `/api` na backend na porte 8000, takže musia bežať oba.
Po otvorení stránky sa prihlásiš účtom založeným vyššie.

## Výslovnosť

Zatiaľ sa používa syntéza reči v prehliadači. Japonský hlas majú vstavaný Chrome a Edge.
Ak aplikácia hlási, že hlas chýba, pridaj ho vo Windows: Nastavenia → Čas a jazyk → Reč →
Pridať hlasy → Japončina.

### Hodnotenie výslovnosti (Azure Speech)

Tlačidlo „🎙 Vyslov to“ sa objaví, keď má backend nastavený Azure Speech kľúč:

1. V [Azure portáli](https://portal.azure.com) vytvor prostriedok **Speech service**
   s cenovou úrovňou **Free F0** (napr. oblasť West Europe).
2. V časti *Keys and Endpoint* skopíruj **Key 1** a **Location/Region**.
3. Do súboru `backend\.env` (nie je v gite) pridaj dva riadky, napríklad:

   ```
   LINGUARA_AZURE_SPEECH_KEY=sem-vloz-kluc
   LINGUARA_AZURE_SPEECH_REGION=westeurope
   ```

4. Reštartuj backend. Pri prvom nahrávaní prehliadač požiada o povolenie mikrofónu.

Kľúč nikomu neposielaj a necommituj. Ak prostriedok používa vlastnú doménu, namiesto oblasti
sa dá nastaviť celá adresa: `LINGUARA_AZURE_SPEECH_ENDPOINT=https://<názov>.cognitiveservices.azure.com/stt/speech/recognition/conversation/cognitiveservices/v1`.

## Databáza

- Lokálne sa používa SQLite súbor `backend/linguara.db` (nie je v gite).
- Online stačí nastaviť `LINGUARA_DATABASE_URL` na PostgreSQL (Supabase/Neon).
- Po zmene modelov v `backend/app/models/` vytvor migráciu:
  `uv run alembic revision --autogenerate -m "popis zmeny"` a skontroluj vygenerovaný súbor.

## Kontroly

```powershell
# backend
cd backend
uv run pytest
uv run ruff check .
uv run ruff format .

# frontend
cd frontend
npm test
npm run check        # kontrola typov
npm run lint
npm run format
```

## Odporúčaný editor

VS Code s rozšíreniami Python, Ruff, Svelte, Prettier a ESLint
(frontend ich odporučí sám cez `frontend/.vscode/extensions.json`).
