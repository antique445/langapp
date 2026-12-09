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

### 2. Backend (terminál č. 1)

```powershell
cd backend
uv sync                                       # vytvorí .venv a nainštaluje závislosti
uv run uvicorn app.main:app --reload          # http://localhost:8000
```

Dokumentácia API je na http://localhost:8000/docs.

### 3. Frontend (terminál č. 2)

```powershell
cd frontend
npm install
npm run dev                                   # http://localhost:5173
```

Frontend počas vývoja posiela volania `/api` na backend na porte 8000, takže musia bežať oba.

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
