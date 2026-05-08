# Job Hunt CRM + Interview Prep Agent

Monorepo containing:
- FastAPI backend (CRM + RAG endpoints)
- MCP server with read-only tools for the CRM (+ optional RAG tool)
- React (MUI, JavaScript) frontend
- Local dev infra: Postgres + pgvector + MinIO (S3-compatible)

## Local dev (recommended)

### 1) Start infra

```bash
docker compose -f infra/docker-compose.yml up -d
```

### 2) Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

Backend docs: http://localhost:8000/docs

If port `8000` is already in use, pick another port:

```bash
uvicorn app.main:app --reload --port 8010
```

### 3) MCP server

```bash
cd mcp_server
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python server.py
```

### 4) Frontend

```bash
cd frontend
npm install
npm run dev
```

If you ran the backend on a different port, point the frontend at it:

```bash
VITE_API_BASE_URL=http://localhost:8010 npm run dev
```

## Environment variables

Backend and MCP server share the same env variables. For local dev you can create a `.env` file at the repo root or export variables:

- `DATABASE_URL` (default: `postgresql+psycopg://job:job@localhost:5432/job_hunt`)
- `S3_ENDPOINT_URL` (default: `http://localhost:9000`)
- `S3_ACCESS_KEY_ID` (default: `minioadmin`)
- `S3_SECRET_ACCESS_KEY` (default: `minioadmin`)
- `S3_BUCKET_NAME` (default: `documents`)
- `S3_REGION` (default: `us-east-1`)
- `EMBEDDING_MODEL_NAME` (default: `sentence-transformers/all-MiniLM-L6-v2`)

## Notes

- RAG ingestion MVP is manual PDF upload.
- PDFs that are scans/images may not extract text (no OCR in MVP).
