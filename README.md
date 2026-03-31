# BrewFlow

## Backend MVP Bootstrap

The repository now includes a minimal FastAPI backend skeleton under `backend/`.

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
└── requirements.txt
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
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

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

### Run Tests

```bash
cd backend
pytest
```
