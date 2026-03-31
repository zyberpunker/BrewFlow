# BrewFlow

## Backend MVP Bootstrap

The repository now includes a minimal FastAPI backend skeleton under `backend/`.
It also includes a React + TypeScript + Vite frontend shell under `frontend/`.

### Structure

```text
backend/
├── app/
│   ├── api/routes/
│   ├── core/
│   ├── models/
│   ├── planner/
│   ├── services/
│   └── main.py
├── Dockerfile
├── requirements.txt
frontend/
├── src/
├── package.json
└── vite.config.ts
```

### Current Models

The backend now includes explicit schemas for:

- recipes
- fermentation steps and profiles
- ingredients
- chamber input
- schedule entries and plan results
- request/response payloads for `/recipes/import` and `/plan`

### Run Locally

```bash
# backend
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

```bash
# frontend
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

The frontend runs on `http://127.0.0.1:5173` by default.

### Health Check

Once the app is running, verify it with:

```bash
curl http://127.0.0.1:8000/health
```

Expected response:

```json
{"status":"ok"}
```

### Run With Docker Compose

```bash
docker compose up --build
```

The backend will be available on `http://127.0.0.1:8000`.

The compose setup is intended for development:

- source code is mounted into the container
- `uvicorn` runs with `--reload`
- backend is exposed on port `8000`

### Run Tests With Docker Compose

```bash
docker compose run --rm backend-test
```

### Stop The Stack

```bash
docker compose down
```

### Recommended Local Workflow

Use one of these two paths:

```bash
# Option 1: local Python environment
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

```bash
# Option 1 continued: local frontend
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

```bash
# Option 2: Docker Compose for backend
docker compose up --build
docker compose run --rm backend-test
docker compose down
```

### Run Tests

```bash
cd backend
pytest
```

### Frontend Notes

- The frontend shell uses `VITE_API_BASE_URL` to reach the backend.
- `frontend/src/lib/api.ts` contains the initial API client for `/recipes/import` and `/plan`.
- The initial UI includes:
  - a recipe import panel
  - a plan generation panel
  - a recipe list preview
  - a schedule preview based on planner output

### Build Frontend

```bash
cd frontend
npm install
npm run build
```
